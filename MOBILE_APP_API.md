# BitCrack Randomiser Mobile API Documentation

## Overview
Complete REST API for Android (APK) and iOS mobile applications to control Bitcoin puzzle solving workers.

## Base URL
```
Production: https://your-domain.com/api
Development: http://localhost:8000/api
```

## Authentication

### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "string",
  "email": "string",
  "password": "string"
}

Response:
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "username": "string"
}
```

### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "string",
  "password": "string"
}

Response:
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "string",
    "email": "string"
  }
}
```

## Worker Management

### Create Worker
```http
POST /api/workers/create
Authorization: Bearer {token}
Content-Type: application/json

{
  "worker_name": "GPU-Miner-01",
  "puzzle_number": 68,
  "gpu_index": 0,
  "custom_range": "8000000:8FFFFFF" // optional
}

Response:
{
  "success": true,
  "worker_id": "worker_1_abc123",
  "status": "created"
}
```

### Control Worker
```http
POST /api/workers/control
Authorization: Bearer {token}
Content-Type: application/json

{
  "worker_id": "worker_1_abc123",
  "action": "start" // start, stop, pause, resume
}

Response:
{
  "success": true,
  "worker_id": "worker_1_abc123",
  "action": "start",
  "result": {
    "status": "started",
    "command": "cuBitCrack -d 0 ...",
    "pid": 12345
  }
}
```

### List Workers
```http
GET /api/workers/list
Authorization: Bearer {token}

Response:
{
  "success": true,
  "workers": [
    {
      "worker_id": "worker_1_abc123",
      "worker_name": "GPU-Miner-01",
      "status": "running",
      "puzzle_number": 68,
      "hash_rate": 5234567,
      "progress": 45.2,
      "keys_checked": 1234567890
    }
  ]
}
```

### Get Worker Status
```http
GET /api/workers/{worker_id}/status
Authorization: Bearer {token}

Response:
{
  "success": true,
  "worker_id": "worker_1_abc123",
  "status": {
    "worker_id": "worker_1_abc123",
    "status": "running",
    "hash_rate": 5234567,
    "progress": 45.2,
    "start_range": "8000000000000000",
    "end_range": "80000FFFFFFFFFF",
    "created_at": "2025-01-01T10:00:00",
    "started_at": "2025-01-01T10:01:00"
  }
}
```

## Vanity Search

### Start Vanity Search
```http
POST /api/vanity/search
Authorization: Bearer {token}
Content-Type: application/json

{
  "prefix": "Bitcoin",
  "puzzle_number": null, // optional
  "case_sensitive": false
}

Response:
{
  "success": true,
  "search_id": "search_xyz789",
  "prefix": "Bitcoin",
  "status": "searching"
}
```

### Get Vanity Results
```http
GET /api/vanity/results/{search_id}
Authorization: Bearer {token}

Response:
{
  "success": true,
  "search_id": "search_xyz789",
  "results": {
    "search_id": "search_xyz789",
    "status": "found",
    "addresses_checked": 12345678,
    "results": [
      {
        "address": "1BitcoinABC123...",
        "private_key": "0123456789ABCDEF...",
        "public_key": "04ABCDEF...",
        "found_at": "2025-01-01T10:15:30"
      }
    ]
  }
}
```

## Pool Operations

### Request Range
```http
POST /api/pool/request-range
Authorization: Bearer {token}
Content-Type: application/json

{
  "puzzle_number": 68,
  "custom_range": null // optional
}

Response:
{
  "success": true,
  "range": {
    "range_id": "range_abc123",
    "puzzle_number": 68,
    "start_range": "8000000000000000",
    "end_range": "80000FFFFFFFFFF",
    "target_address": "13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so",
    "proof_addresses": [
      {
        "address": "1ABC...",
        "private_key_hint": "80001234..."
      }
    ]
  }
}
```

### Submit Range
```http
POST /api/pool/submit-range?range_id={range_id}
Authorization: Bearer {token}
Content-Type: application/json

["proof_key_1", "proof_key_2", "proof_key_3", "proof_key_4", "proof_key_5", "proof_key_6"]

Response:
{
  "success": true,
  "verified": true,
  "contribution_score": 4294967
}
```

## Statistics

### Pool Stats
```http
GET /api/stats/pool

Response:
{
  "success": true,
  "stats": {
    "current_puzzle": 68,
    "total_ranges": 134217728,
    "scanned_ranges": 50000000,
    "active_workers": 25,
    "total_hash_rate": 125000000
  }
}
```

### User Stats
```http
GET /api/stats/user
Authorization: Bearer {token}

Response:
{
  "success": true,
  "stats": {
    "total_ranges_completed": 150,
    "total_keys_checked": 6442450944,
    "contribution_score": 644245
  },
  "workers": [...]
}
```

### Leaderboard
```http
GET /api/leaderboard?limit=50

Response:
{
  "success": true,
  "leaderboard": [
    {
      "rank": 1,
      "worker_name": "GPU-Farm-01",
      "contribution_score": 5000000,
      "ranges_completed": 50000
    }
  ]
}
```

## WebSocket (Real-time Updates)

### Connect
```javascript
const ws = new WebSocket('wss://your-domain.com/ws/updates/{token}');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Update:', data);
  // {
  //   "type": "worker_update",
  //   "data": [...workers],
  //   "timestamp": "2025-01-01T10:00:00"
  // }
};
```

## System Info
```http
GET /api/system/info
Authorization: Bearer {token}

Response:
{
  "success": true,
  "cpu_count": 16,
  "memory_total": 68719476736,
  "memory_available": 34359738368,
  "gpus": [
    {"name": "NVIDIA RTX 4090", "memory": "24GB"}
  ],
  "bitcrack_available": true,
  "vanitysearch_available": true
}
```

## Error Responses

All endpoints return errors in this format:
```json
{
  "detail": "Error message description"
}
```

HTTP Status Codes:
- 400: Bad Request
- 401: Unauthorized (invalid/expired token)
- 403: Forbidden
- 404: Not Found
- 500: Internal Server Error

## Mobile App Implementation Guide

### Android (Kotlin)
```kotlin
// Add dependencies to build.gradle
dependencies {
    implementation 'com.squareup.retrofit2:retrofit:2.9.0'
    implementation 'com.squareup.retrofit2:converter-gson:2.9.0'
    implementation 'com.squareup.okhttp3:logging-interceptor:4.9.0'
}

// API Interface
interface BitCrackAPI {
    @POST("auth/login")
    suspend fun login(@Body credentials: LoginRequest): LoginResponse
    
    @GET("workers/list")
    suspend fun getWorkers(@Header("Authorization") token: String): WorkersResponse
    
    @POST("workers/create")
    suspend fun createWorker(
        @Header("Authorization") token: String,
        @Body worker: WorkerCreate
    ): WorkerResponse
}
```

### iOS (Swift)
```swift
// API Service
class BitCrackAPIService {
    let baseURL = "https://your-domain.com/api"
    
    func login(username: String, password: String) async throws -> LoginResponse {
        let url = URL(string: "\(baseURL)/auth/login")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = ["username": username, "password": password]
        request.httpBody = try JSONEncoder().encode(body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        return try JSONDecoder().decode(LoginResponse.self, from: data)
    }
    
    func getWorkers(token: String) async throws -> [Worker] {
        let url = URL(string: "\(baseURL)/workers/list")!
        var request = URLRequest(url: url)
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        
        let (data, _) = try await URLSession.shared.data(for: request)
        let response = try JSONDecoder().decode(WorkersResponse.self, from: data)
        return response.workers
    }
}
```

### React Native
```javascript
import axios from 'axios';

const API = axios.create({
  baseURL: 'https://your-domain.com/api',
});

// Login
export const login = async (username, password) => {
  const response = await API.post('/auth/login', { username, password });
  return response.data;
};

// Get Workers
export const getWorkers = async (token) => {
  const response = await API.get('/workers/list', {
    headers: { Authorization: `Bearer ${token}` }
  });
  return response.data.workers;
};

// WebSocket
export const connectWebSocket = (token) => {
  const ws = new WebSocket(`wss://your-domain.com/ws/updates/${token}`);
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    // Handle worker updates
  };
  
  return ws;
};
```

## Security Notes

1. **Always use HTTPS** in production
2. **Store tokens securely** (Keychain/KeyStore)
3. **Implement token refresh** mechanism
4. **Validate all inputs** on client side
5. **Handle network errors** gracefully
6. **Use certificate pinning** for enhanced security

## Rate Limiting

- Authentication: 5 requests/minute
- Worker operations: 60 requests/minute
- Statistics: 120 requests/minute
- WebSocket: 1 connection per user

## Support

For mobile app development support:
- API Documentation: https://docs.btcpuzzle.info/mobile
- GitHub Issues: https://github.com/bitcrackrandomiser/mobile
- Telegram: @bitcrackrandomiser
