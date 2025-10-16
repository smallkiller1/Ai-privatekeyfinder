"""
SSH Remote Worker Manager
Handles remote GPU worker connections using SSH with AES-128-CBC encryption
"""

import subprocess
import logging
import json
import os
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class SSHWorkerManager:
    """Manage remote GPU workers via SSH with AES-128-CBC encryption"""
    
    def __init__(self):
        self.ssh_config_path = os.path.join(os.getcwd(), '.ssh', 'config')
        self.workers_config_path = '/tmp/ssh_workers.json'
        self._init_workers_storage()
    
    def _init_workers_storage(self):
        """Initialize workers storage file"""
        if not os.path.exists(self.workers_config_path):
            with open(self.workers_config_path, 'w') as f:
                json.dump([], f)
    
    def add_remote_worker(self, worker_config: Dict) -> Dict:
        """
        Add a remote GPU worker
        
        Args:
            worker_config: {
                'name': 'gpu-worker-1',
                'host': '192.168.1.100',
                'user': 'miner',
                'port': 22,
                'ssh_key_path': '~/.ssh/bitbill_rsa',
                'gpu_type': 'NVIDIA RTX 4090',
                'cuda_enabled': True
            }
        """
        try:
            # Load existing workers
            with open(self.workers_config_path, 'r') as f:
                workers = json.load(f)
            
            # Add new worker
            worker_config['added_at'] = datetime.now().isoformat()
            worker_config['status'] = 'configured'
            workers.append(worker_config)
            
            # Save updated workers
            with open(self.workers_config_path, 'w') as f:
                json.dump(workers, f, indent=2)
            
            logger.info(f"Added remote worker: {worker_config['name']}")
            return {"success": True, "worker": worker_config}
        
        except Exception as e:
            logger.error(f"Error adding remote worker: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def connect_worker(self, worker_name: str) -> Dict:
        """Test SSH connection to remote worker using AES-128-CBC"""
        try:
            # Load worker config
            with open(self.workers_config_path, 'r') as f:
                workers = json.load(f)
            
            worker = next((w for w in workers if w['name'] == worker_name), None)
            if not worker:
                return {"success": False, "error": "Worker not found"}
            
            # Build SSH command with AES-128-CBC cipher and complete fallback list
            ssh_cmd = [
                'ssh',
                '-o', 'Ciphers=aes128-cbc,aes256-gcm@openssh.com,chacha20-poly1305@openssh.com,aes256-ctr,aes192-ctr,aes128-ctr',
                '-o', 'StrictHostKeyChecking=accept-new',
                '-o', 'PasswordAuthentication=no',
                '-o', 'ConnectTimeout=10',
                '-p', str(worker.get('port', 22)),
                '-i', os.path.expanduser(worker.get('ssh_key_path', '~/.ssh/bitbill_rsa')),
                f"{worker['user']}@{worker['host']}",
                'echo "Connected successfully"'
            ]
            
            # Test connection
            result = subprocess.run(
                ssh_cmd,
                capture_output=True,
                text=True,
                timeout=15
            )
            
            if result.returncode == 0:
                logger.info(f"Successfully connected to worker: {worker_name}")
                return {"success": True, "output": result.stdout}
            else:
                logger.error(f"Connection failed: {result.stderr}")
                return {"success": False, "error": result.stderr}
        
        except Exception as e:
            logger.error(f"Error connecting to worker: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def execute_remote_command(self, worker_name: str, command: str) -> Dict:
        """Execute command on remote worker via SSH"""
        try:
            # Load worker config
            with open(self.workers_config_path, 'r') as f:
                workers = json.load(f)
            
            worker = next((w for w in workers if w['name'] == worker_name), None)
            if not worker:
                return {"success": False, "error": "Worker not found"}
            
            # Build SSH command with complete cipher fallback list
            ssh_cmd = [
                'ssh',
                '-o', 'Ciphers=aes128-cbc,aes256-gcm@openssh.com,chacha20-poly1305@openssh.com,aes256-ctr,aes192-ctr,aes128-ctr',
                '-o', 'StrictHostKeyChecking=accept-new',
                '-o', 'PasswordAuthentication=no',
                '-p', str(worker.get('port', 22)),
                '-i', os.path.expanduser(worker.get('ssh_key_path', '~/.ssh/bitbill_rsa')),
                f"{worker['user']}@{worker['host']}",
                command
            ]
            
            # Execute command
            result = subprocess.run(
                ssh_cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr if result.returncode != 0 else None
            }
        
        except Exception as e:
            logger.error(f"Error executing remote command: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _validate_hex_range(self, range_value: str) -> bool:
        """Validate that a range value is a valid hexadecimal string"""
        import re
        # Must be valid hex (0-9, a-f, A-F only), length 1-64 characters
        hex_pattern = re.compile(r'^[0-9a-fA-F]{1,64}$')
        return bool(hex_pattern.match(range_value))
    
    def start_remote_mining(self, worker_name: str, puzzle_number: int, start_range: str, end_range: str) -> Dict:
        """Start BitCrack mining on remote worker"""
        try:
            # Validate hex ranges to prevent command injection
            if not self._validate_hex_range(start_range):
                return {
                    "success": False,
                    "error": f"Invalid start_range format. Must be hexadecimal (0-9, a-f, A-F), got: {start_range}"
                }
            
            if not self._validate_hex_range(end_range):
                return {
                    "success": False,
                    "error": f"Invalid end_range format. Must be hexadecimal (0-9, a-f, A-F), got: {end_range}"
                }
            
            # Map puzzle numbers to target Bitcoin addresses
            puzzle_addresses = {
                66: "13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so",
                67: "1BY8GQbnueYofwSuFAT3USAhGjPrkxDdW9",
                68: "1MVDYgVaSN6iKKEsbzRUAYFrYJadLYZvvZ",
                69: "19vkiEajfhuZ8bs8Zu2jgmC6oqZbWqhxhG",
                70: "19YZECXj3SxEZMoUeJ1yiPsw8xANe7M7QR",
                # Add more puzzle addresses as needed
            }
            
            # Get target address for puzzle number
            target_address = puzzle_addresses.get(puzzle_number)
            if not target_address:
                return {
                    "success": False,
                    "error": f"Puzzle {puzzle_number} not configured. Available puzzles: {list(puzzle_addresses.keys())}"
                }
            
            # Sanitize puzzle number for safe use in filenames
            safe_puzzle_num = int(puzzle_number)
            
            # Build BitCrack command with validated parameters
            # Using validated hex strings directly (no shell metacharacters possible)
            mining_command = f"""
            cd /opt/bitcrack && \
            nohup ./cuBitCrack \
                -b 256 -t 256 -p 1024 \
                --keyspace {start_range}:{end_range} \
                -o /tmp/found_puzzle_{safe_puzzle_num}.txt \
                {target_address} > /tmp/mining_puzzle_{safe_puzzle_num}.log 2>&1 &
            """
            
            # Execute on remote worker
            result = self.execute_remote_command(worker_name, mining_command)
            
            if result['success']:
                logger.info(f"Started mining puzzle {puzzle_number} on worker: {worker_name} targeting {target_address} with range {start_range}:{end_range}")
            
            return result
        
        except Exception as e:
            logger.error(f"Error starting remote mining: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_worker_status(self, worker_name: str) -> Dict:
        """Get remote worker status and GPU info"""
        try:
            # Check GPU status
            gpu_command = "nvidia-smi --query-gpu=name,temperature.gpu,utilization.gpu,memory.used,memory.total --format=csv,noheader"
            result = self.execute_remote_command(worker_name, gpu_command)
            
            if result['success']:
                return {
                    "success": True,
                    "worker": worker_name,
                    "gpu_info": result['output'],
                    "status": "online"
                }
            else:
                return {
                    "success": False,
                    "worker": worker_name,
                    "status": "offline",
                    "error": result.get('error')
                }
        
        except Exception as e:
            logger.error(f"Error getting worker status: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def list_workers(self) -> List[Dict]:
        """List all configured remote workers"""
        try:
            with open(self.workers_config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error listing workers: {str(e)}")
            return []
    
    def remove_worker(self, worker_name: str) -> Dict:
        """Remove a remote worker"""
        try:
            with open(self.workers_config_path, 'r') as f:
                workers = json.load(f)
            
            workers = [w for w in workers if w['name'] != worker_name]
            
            with open(self.workers_config_path, 'w') as f:
                json.dump(workers, f, indent=2)
            
            logger.info(f"Removed worker: {worker_name}")
            return {"success": True, "message": f"Worker {worker_name} removed"}
        
        except Exception as e:
            logger.error(f"Error removing worker: {str(e)}")
            return {"success": False, "error": str(e)}
