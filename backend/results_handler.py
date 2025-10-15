"""
Results Handler - Manages found Bitcoin private keys and sends to configured address
"""
import os
import logging
from typing import Dict, List, Optional
from datetime import datetime
import json
import requests

logger = logging.getLogger(__name__)

class ResultsHandler:
    """Handle found Bitcoin private keys and puzzle solutions"""
    
    def __init__(self):
        self.results_file = "/tmp/bitbill_results.json"
        self.config_file = "/tmp/bitbill_config.json"
        self.notification_endpoint = os.getenv("RESULTS_NOTIFICATION_URL", None)
        
        # Initialize storage and load configuration
        self._init_results_storage()
        self._load_config()
        
        # Set target address from config or environment
        if not hasattr(self, 'target_address') or not self.target_address:
            self.target_address = os.getenv("RESULTS_BITCOIN_ADDRESS", "17KY53Zb7QU3RePErsXSRHG1y5rZb9Rsfw")
            self._save_config()  # Save initial config
    
    def _init_results_storage(self):
        """Initialize results storage file"""
        if not os.path.exists(self.results_file):
            with open(self.results_file, 'w') as f:
                json.dump([], f)
    
    def _load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.target_address = config.get('target_address', '')
                    logger.info(f"Loaded configuration: target_address={self.target_address}")
        except Exception as e:
            logger.error(f"Error loading config: {str(e)}")
            self.target_address = ''
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            config = {
                'target_address': self.target_address,
                'updated_at': datetime.now().isoformat()
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"Configuration saved: target_address={self.target_address}")
        except Exception as e:
            logger.error(f"Error saving config: {str(e)}")
    
    def get_target_address(self) -> str:
        """Get configured target Bitcoin address for results"""
        return self.target_address
    
    def set_target_address(self, address: str) -> bool:
        """Set target Bitcoin address for results"""
        try:
            # Basic Bitcoin address validation
            if not address or len(address) < 26 or len(address) > 35:
                logger.error(f"Invalid Bitcoin address format: {address}")
                return False
            
            self.target_address = address
            self._save_config()  # Persist to disk
            logger.info(f"Target address updated and saved to: {address}")
            return True
        except Exception as e:
            logger.error(f"Error setting target address: {str(e)}")
            return False
    
    def save_result(self, result: Dict) -> Dict:
        """
        Save found result and send notification
        
        Args:
            result: Dict containing address, private_key, public_key, etc.
        
        Returns:
            Dict with status and details
        """
        try:
            # Add metadata
            result['target_address'] = self.target_address
            result['saved_at'] = datetime.now().isoformat()
            result['status'] = 'saved'
            
            # Load existing results
            with open(self.results_file, 'r') as f:
                results = json.load(f)
            
            # Append new result
            results.append(result)
            
            # Save back to file
            with open(self.results_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            logger.info(f"Result saved: {result.get('address', 'Unknown')} -> {self.target_address}")
            
            # Send notification if endpoint configured
            if self.notification_endpoint:
                self._send_notification(result)
            
            return {
                'success': True,
                'result': result,
                'target_address': self.target_address,
                'message': f'Result saved and will be sent to {self.target_address}'
            }
            
        except Exception as e:
            logger.error(f"Error saving result: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to save result'
            }
    
    def _send_notification(self, result: Dict):
        """Send notification to external endpoint"""
        if not self.notification_endpoint:
            return
            
        try:
            response = requests.post(
                self.notification_endpoint,
                json={
                    'type': 'bitcoin_key_found',
                    'target_address': self.target_address,
                    'result': result
                },
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"Notification sent successfully to {self.notification_endpoint}")
            else:
                logger.warning(f"Notification failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error sending notification: {str(e)}")
    
    def get_all_results(self) -> List[Dict]:
        """Get all saved results"""
        try:
            with open(self.results_file, 'r') as f:
                results = json.load(f)
            return results
        except Exception as e:
            logger.error(f"Error loading results: {str(e)}")
            return []
    
    def get_results_summary(self) -> Dict:
        """Get summary of all results"""
        results = self.get_all_results()
        
        return {
            'total_results': len(results),
            'target_address': self.target_address,
            'results': results[-10:] if len(results) > 10 else results,  # Last 10 results
            'notification_endpoint': self.notification_endpoint or 'Not configured'
        }
    
    def export_results(self, format: str = 'json') -> str:
        """Export results in specified format"""
        results = self.get_all_results()
        
        if format == 'json':
            return json.dumps({
                'target_address': self.target_address,
                'export_date': datetime.now().isoformat(),
                'total_results': len(results),
                'results': results
            }, indent=2)
        
        elif format == 'csv':
            # CSV export
            csv_lines = ['address,private_key,public_key,found_at,target_address']
            for r in results:
                csv_lines.append(
                    f"{r.get('address','')},{r.get('private_key','')},{r.get('public_key','')},{r.get('found_at','')},{r.get('target_address','')}"
                )
            return '\n'.join(csv_lines)
        
        else:
            return json.dumps(results, indent=2)
