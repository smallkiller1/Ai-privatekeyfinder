from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, BackgroundTasks, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import asyncio
import os
from datetime import datetime, timedelta
import jwt
from jose import JWTError
import hashlib
from passlib.context import CryptContext

# Initialize FastAPI
app = FastAPI(
    title="Bitbill API",
    description="Backend API for Bitcoin puzzle solving with BitCrack and VanitySearch",
    version="2.0.0"
)

# CORS for mobile apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Secret Key - REQUIRED, no insecure defaults
SECRET_KEY = os.getenv("SESSION_SECRET") or os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "SECURITY ERROR: JWT secret key not configured. "
        "Set SESSION_SECRET or JWT_SECRET_KEY environment variable."
    )

ALGORITHM = "HS256"

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

# Models
class UserRegister(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class WorkerCreate(BaseModel):
    worker_name: str
    puzzle_number: int
    gpu_index: int
    custom_range: Optional[str] = None

class WorkerControl(BaseModel):
    worker_id: str
    action: str  # start, stop, pause, resume

class VanitySearch(BaseModel):
    prefix: str
    puzzle_number: Optional[int] = None
    case_sensitive: bool = False

class RangeRequest(BaseModel):
    puzzle_number: int
    custom_range: Optional[str] = None

class ReplitAuthLogin(BaseModel):
    replit_user: str

class ResultSubmission(BaseModel):
    address: str
    private_key: str
    public_key: Optional[str] = None
    puzzle_number: Optional[int] = None
    worker_id: Optional[str] = None
    found_at: Optional[str] = None

class AddressConfig(BaseModel):
    bitcoin_address: str

class SSHWorkerConfig(BaseModel):
    name: str
    host: str
    user: str
    port: int = 22
    ssh_key_path: str = "~/.ssh/bitbill_rsa"
    gpu_type: Optional[str] = None
    cuda_enabled: bool = True

class RemoteMiningConfig(BaseModel):
    worker_name: str
    puzzle_number: int
    start_range: str
    end_range: str

# Helper functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(hours=24))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication endpoints
@app.post("/api/auth/register")
async def register(user: UserRegister):
    """Register new user for mobile app"""
    # Import auth service
    from services.auth_service import AuthService
    auth_service = AuthService()
    
    success, message = auth_service.register_user(user.username, user.email, user.password)
    
    if success:
        token = create_access_token({"sub": user.username})
        return {
            "success": True,
            "token": token,
            "username": user.username
        }
    else:
        raise HTTPException(status_code=400, detail=message)

@app.post("/api/auth/login")
async def login(user: UserLogin):
    """Login for mobile app"""
    from services.auth_service import AuthService
    auth_service = AuthService()
    
    success, user_data = auth_service.login_user(user.username, user.password)
    
    if success and user_data:
        token = create_access_token({"sub": user_data['username'], "user_id": user_data['id']})
        return {
            "success": True,
            "token": token,
            "user": user_data
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

# Replit Auth endpoint DISABLED for security reasons
# Environment variables are server-side and would authenticate all visitors as owner
# This would be an authentication bypass vulnerability
# Use standard login/register endpoints instead

# Worker management endpoints
@app.post("/api/workers/create")
async def create_worker(worker: WorkerCreate, user=Depends(verify_token)):
    """Create a new worker instance"""
    from backend.worker_manager import WorkerManager
    worker_manager = WorkerManager()
    
    worker_id = await worker_manager.create_worker(
        user_id=user['user_id'],
        worker_name=worker.worker_name,
        puzzle_number=worker.puzzle_number,
        gpu_index=worker.gpu_index,
        custom_range=worker.custom_range
    )
    
    return {
        "success": True,
        "worker_id": worker_id,
        "status": "created"
    }

@app.post("/api/workers/control")
async def control_worker(control: WorkerControl, user=Depends(verify_token)):
    """Control worker (start/stop/pause/resume)"""
    from backend.worker_manager import WorkerManager
    worker_manager = WorkerManager()
    
    result = await worker_manager.control_worker(control.worker_id, control.action, user['user_id'])
    
    return {
        "success": True,
        "worker_id": control.worker_id,
        "action": control.action,
        "result": result
    }

@app.get("/api/workers/list")
async def list_workers(user=Depends(verify_token)):
    """Get all workers for authenticated user"""
    from backend.worker_manager import WorkerManager
    worker_manager = WorkerManager()
    
    workers = await worker_manager.get_user_workers(user['user_id'])
    
    return {
        "success": True,
        "workers": workers
    }

@app.get("/api/workers/{worker_id}/status")
async def get_worker_status(worker_id: str, user=Depends(verify_token)):
    """Get detailed worker status"""
    from backend.worker_manager import WorkerManager
    worker_manager = WorkerManager()
    
    status = await worker_manager.get_worker_status(worker_id, user['user_id'])
    
    return {
        "success": True,
        "worker_id": worker_id,
        "status": status
    }

# VanitySearch endpoints
@app.post("/api/vanity/search")
async def vanity_search(search: VanitySearch, user=Depends(verify_token)):
    """Start vanity address search"""
    from backend.vanity_manager import VanityManager
    vanity_manager = VanityManager()
    
    search_id = await vanity_manager.start_search(
        user_id=user['user_id'],
        prefix=search.prefix,
        puzzle_number=search.puzzle_number,
        case_sensitive=search.case_sensitive
    )
    
    return {
        "success": True,
        "search_id": search_id,
        "prefix": search.prefix,
        "status": "searching"
    }

@app.get("/api/vanity/results/{search_id}")
async def get_vanity_results(search_id: str, user=Depends(verify_token)):
    """Get vanity search results"""
    from backend.vanity_manager import VanityManager
    vanity_manager = VanityManager()
    
    results = await vanity_manager.get_results(search_id, user['user_id'])
    
    return {
        "success": True,
        "search_id": search_id,
        "results": results
    }

# Pool endpoints
@app.post("/api/pool/request-range")
async def request_range(request: RangeRequest, user=Depends(verify_token)):
    """Request a range from the pool"""
    from backend.pool_manager import PoolManager
    pool_manager = PoolManager()
    
    range_data = await pool_manager.request_range(
        user_id=user['user_id'],
        puzzle_number=request.puzzle_number,
        custom_range=request.custom_range
    )
    
    return {
        "success": True,
        "range": range_data
    }

@app.post("/api/pool/submit-range")
async def submit_range(range_id: str, proof_keys: List[str], user=Depends(verify_token)):
    """Submit completed range with proof keys"""
    from backend.pool_manager import PoolManager
    pool_manager = PoolManager()
    
    result = await pool_manager.submit_range(
        user_id=user['user_id'],
        range_id=range_id,
        proof_keys=proof_keys
    )
    
    return {
        "success": True,
        "verified": result['verified'],
        "contribution_score": result['score']
    }

# Statistics endpoints
@app.get("/api/stats/pool")
async def get_pool_stats(puzzle_number: int = 68):
    """Get real pool statistics from btcpuzzle.info"""
    from backend.real_pool_client import RealPoolClient
    pool_client = RealPoolClient()
    
    pool_stats = pool_client.get_pool_stats(puzzle_number)
    
    return {
        "success": True,
        "stats": pool_stats
    }

@app.get("/api/stats/user")
async def get_user_stats(user=Depends(verify_token)):
    """Get user-specific statistics"""
    from services.auth_service import AuthService
    auth_service = AuthService()
    
    stats = auth_service.get_user_stats(user['user_id'])
    workers = auth_service.get_user_workers(user['user_id'])
    
    return {
        "success": True,
        "stats": stats,
        "workers": workers
    }

@app.get("/api/leaderboard")
async def get_leaderboard(limit: int = 50):
    """Get leaderboard"""
    from services.api_client import BTCPuzzleAPI
    api_client = BTCPuzzleAPI()
    
    leaderboard = api_client.get_leaderboard(limit)
    
    return {
        "success": True,
        "leaderboard": leaderboard
    }

# Cloud search endpoints
@app.post("/api/cloud/deploy-worker")
async def deploy_cloud_worker(gpu_type: str, region: str, user=Depends(verify_token)):
    """Deploy a new cloud GPU worker"""
    from backend.cloud_coordinator import CloudCoordinator
    cloud = CloudCoordinator()
    
    worker_id = await cloud.deploy_worker(gpu_type, region, user['user_id'])
    
    return {
        "success": True,
        "worker_id": worker_id,
        "status": "deployed"
    }

@app.get("/api/cloud/workers")
async def get_cloud_workers(user=Depends(verify_token)):
    """Get all cloud workers for user"""
    from backend.cloud_coordinator import CloudCoordinator
    cloud = CloudCoordinator()
    
    workers = await cloud.get_all_workers(user['user_id'])
    
    return {
        "success": True,
        "workers": workers
    }

@app.post("/api/cloud/search")
async def cloud_vanity_search(
    prefix: str,
    worker_ids: List[str],
    case_sensitive: bool = False,
    user=Depends(verify_token)
):
    """Start cloud-distributed vanity search"""
    from backend.cloud_coordinator import CloudCoordinator
    cloud = CloudCoordinator()
    
    search_id = f"cloud_search_{int(datetime.now().timestamp())}"
    
    task = await cloud.assign_search_task(search_id, prefix, worker_ids, case_sensitive)
    
    return {
        "success": True,
        "search_id": search_id,
        "task": task
    }

@app.get("/api/cloud/search/{search_id}")
async def get_cloud_search_status(search_id: str, user=Depends(verify_token)):
    """Get cloud search status"""
    from backend.cloud_coordinator import CloudCoordinator
    cloud = CloudCoordinator()
    
    status = await cloud.get_search_status(search_id)
    
    return {
        "success": True,
        "search": status
    }

# WebSocket for vanity search real-time updates
@app.websocket("/ws/vanity/{search_id}/{token}")
async def websocket_vanity_updates(websocket: WebSocket, search_id: str, token: str):
    """WebSocket for real-time vanity search updates"""
    try:
        # Verify token
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get('user_id')
            
            if not user_id:
                await websocket.close(code=1008, reason="Invalid token")
                return
        except JWTError:
            await websocket.close(code=1008, reason="Invalid token")
            return
        
        await manager.connect(websocket)
        
        from backend.cloud_coordinator import CloudCoordinator
        cloud = CloudCoordinator()
        
        try:
            while True:
                # Get search status
                status = await cloud.get_search_status(search_id)
                
                if status:
                    await websocket.send_json({
                        "type": "vanity_update",
                        "search_id": search_id,
                        "status": status['status'],
                        "addresses_checked": status['total_addresses_checked'],
                        "results": status['results'],
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    if status['status'] in ['completed', 'stopped']:
                        break
                
                await asyncio.sleep(1)
        except WebSocketDisconnect:
            manager.disconnect(websocket)
    except Exception as e:
        await websocket.close(code=1011, reason=f"Server error: {str(e)}")

# WebSocket endpoint for real-time updates
@app.websocket("/ws/updates/{token}")
async def websocket_updates(websocket: WebSocket, token: str):
    """WebSocket for real-time worker and pool updates"""
    try:
        # Verify token BEFORE accepting connection
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get('user_id')
            
            if not user_id:
                await websocket.close(code=1008, reason="Invalid token: missing user_id")
                return
                
        except jwt.ExpiredSignatureError:
            await websocket.close(code=1008, reason="Token expired")
            return
        except JWTError:
            await websocket.close(code=1008, reason="Invalid token")
            return
        
        # Only connect AFTER successful authentication
        await manager.connect(websocket)
        
        try:
            while True:
                # Send real-time updates every 5 seconds
                from backend.worker_manager import WorkerManager
                worker_manager = WorkerManager()
                
                workers = await worker_manager.get_user_workers(user_id)
                
                await websocket.send_json({
                    "type": "worker_update",
                    "data": workers,
                    "timestamp": datetime.now().isoformat()
                })
                
                await asyncio.sleep(5)
                
        except WebSocketDisconnect:
            manager.disconnect(websocket)
            
    except Exception as e:
        await websocket.close(code=1011, reason=f"Server error: {str(e)}")

# SSH Remote Worker Management (AES-128-CBC)
@app.post("/api/ssh/workers/add")
async def add_ssh_worker(worker: SSHWorkerConfig, user=Depends(verify_token)):
    """Add remote GPU worker via SSH with AES-128-CBC encryption"""
    from backend.ssh_worker import SSHWorkerManager
    ssh_manager = SSHWorkerManager()
    
    result = ssh_manager.add_remote_worker(worker.dict())
    
    if result['success']:
        return {
            "success": True,
            "message": f"Remote worker {worker.name} added successfully",
            "worker": result['worker']
        }
    else:
        raise HTTPException(status_code=400, detail=result['error'])

@app.post("/api/ssh/workers/{worker_name}/connect")
async def test_ssh_connection(worker_name: str, user=Depends(verify_token)):
    """Test SSH connection to remote worker"""
    from backend.ssh_worker import SSHWorkerManager
    ssh_manager = SSHWorkerManager()
    
    result = ssh_manager.connect_worker(worker_name)
    
    if result['success']:
        return {
            "success": True,
            "message": f"Connected to {worker_name}",
            "output": result['output']
        }
    else:
        raise HTTPException(status_code=500, detail=result['error'])

@app.post("/api/ssh/workers/start-mining")
async def start_remote_mining(config: RemoteMiningConfig, user=Depends(verify_token)):
    """Start BitCrack mining on remote worker via SSH"""
    from backend.ssh_worker import SSHWorkerManager
    ssh_manager = SSHWorkerManager()
    
    result = ssh_manager.start_remote_mining(
        config.worker_name,
        config.puzzle_number,
        config.start_range,
        config.end_range
    )
    
    if result['success']:
        return {
            "success": True,
            "message": f"Mining started on {config.worker_name}",
            "output": result['output']
        }
    else:
        raise HTTPException(status_code=500, detail=result['error'])

@app.get("/api/ssh/workers/{worker_name}/status")
async def get_ssh_worker_status(worker_name: str, user=Depends(verify_token)):
    """Get remote worker status and GPU info"""
    from backend.ssh_worker import SSHWorkerManager
    ssh_manager = SSHWorkerManager()
    
    result = ssh_manager.get_worker_status(worker_name)
    
    if result['success']:
        return result
    else:
        raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))

@app.get("/api/ssh/workers/list")
async def list_ssh_workers(user=Depends(verify_token)):
    """List all configured SSH remote workers"""
    from backend.ssh_worker import SSHWorkerManager
    ssh_manager = SSHWorkerManager()
    
    workers = ssh_manager.list_workers()
    
    return {
        "success": True,
        "workers": workers,
        "count": len(workers)
    }

@app.delete("/api/ssh/workers/{worker_name}")
async def remove_ssh_worker(worker_name: str, user=Depends(verify_token)):
    """Remove SSH remote worker"""
    from backend.ssh_worker import SSHWorkerManager
    ssh_manager = SSHWorkerManager()
    
    result = ssh_manager.remove_worker(worker_name)
    
    if result['success']:
        return result
    else:
        raise HTTPException(status_code=500, detail=result['error'])

# Health check
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }

# System info
@app.get("/api/system/info")
async def system_info(user=Depends(verify_token)):
    """Get system information"""
    import psutil
    import subprocess
    
    # Check GPU availability
    gpu_info = []
    try:
        result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            for line in result.stdout.strip().split('\n'):
                name, memory = line.split(',')
                gpu_info.append({"name": name.strip(), "memory": memory.strip()})
    except:
        gpu_info = [{"name": "No NVIDIA GPU detected", "memory": "0"}]
    
    return {
        "success": True,
        "cpu_count": psutil.cpu_count(),
        "memory_total": psutil.virtual_memory().total,
        "memory_available": psutil.virtual_memory().available,
        "gpus": gpu_info,
        "bitcrack_available": os.path.exists("/app/bitcrack/cuBitCrack"),
        "vanitysearch_available": os.path.exists("/app/vanitysearch/vanitysearch")
    }

# Results management endpoints
@app.post("/api/results/submit")
async def submit_result(result: ResultSubmission, user=Depends(verify_token)):
    """Submit found private key result"""
    from backend.results_handler import ResultsHandler
    results_handler = ResultsHandler()
    
    result_data = {
        'address': result.address,
        'private_key': result.private_key,
        'public_key': result.public_key,
        'puzzle_number': result.puzzle_number,
        'worker_id': result.worker_id,
        'found_at': result.found_at or datetime.now().isoformat(),
        'submitted_by': user['user_id']
    }
    
    response = results_handler.save_result(result_data)
    
    return {
        "success": response['success'],
        "target_address": results_handler.get_target_address(),
        "message": response['message']
    }

@app.get("/api/results/config")
async def get_results_config(user=Depends(verify_token)):
    """Get current results configuration"""
    from backend.results_handler import ResultsHandler
    results_handler = ResultsHandler()
    
    return {
        "success": True,
        "bitcoin_address": results_handler.get_target_address(),
        "notification_endpoint": results_handler.notification_endpoint or "Not configured"
    }

@app.post("/api/results/config")
async def set_results_config(config: AddressConfig, user=Depends(verify_token)):
    """Set Bitcoin address for receiving results"""
    from backend.results_handler import ResultsHandler
    results_handler = ResultsHandler()
    
    success = results_handler.set_target_address(config.bitcoin_address)
    
    if success:
        return {
            "success": True,
            "bitcoin_address": results_handler.get_target_address(),
            "message": f"Results address updated to {config.bitcoin_address}"
        }
    else:
        raise HTTPException(status_code=400, detail="Invalid Bitcoin address format")

@app.get("/api/results/summary")
async def get_results_summary(user=Depends(verify_token)):
    """Get summary of all found results"""
    from backend.results_handler import ResultsHandler
    results_handler = ResultsHandler()
    
    summary = results_handler.get_results_summary()
    
    return {
        "success": True,
        **summary
    }

@app.get("/api/results/export")
async def export_results(format: str = 'json', user=Depends(verify_token)):
    """Export all results in specified format"""
    from backend.results_handler import ResultsHandler
    results_handler = ResultsHandler()
    
    if format not in ['json', 'csv']:
        raise HTTPException(status_code=400, detail="Format must be 'json' or 'csv'")
    
    export_data = results_handler.export_results(format)
    
    return {
        "success": True,
        "format": format,
        "data": export_data
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
