# Bitbill - Bitcoin Puzzle Solver

## Overview

Bitbill is a comprehensive Bitcoin puzzle solving platform that coordinates distributed GPU mining for cracking Bitcoin private keys. The system integrates BitCrack (CUDA-accelerated) and VanitySearch tools to perform range-based private key searches across a pool of workers. It provides real-time monitoring, worker management, and **full mobile app support** for remote control of mining operations.

The platform operates as a pool coordinator, distributing search ranges to workers, verifying proof-of-work, and tracking progress across multiple Bitcoin puzzles. Users can deploy workers with NVIDIA or AMD GPUs, monitor performance through a web dashboard, and control operations via **native mobile applications (Android APK & iOS)**.

**Latest Update (Oct 2025):** Added complete FastAPI backend with JWT authentication, WebSocket support, worker management API, mobile app starter code for Android (Kotlin), iOS (Swift), and React Native. New Vanity Search and Cloud Search dashboards with real-time progress tracking and distributed GPU worker coordination.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Streamlit Dashboard (app.py)**
- Real-time monitoring dashboard built with Streamlit
- Bitcoin-themed dark mode UI with orange (#F59E0B) accents
- Component-based architecture with modular UI elements:
  - Authentication UI (components/auth_ui.py)
  - Dashboard overview (components/dashboard.py)
  - Interactive charts (components/charts.py)
  - Data tables (components/tables.py)
- Session state management for user authentication and worker tracking
- WebSocket-style real-time updates using Streamlit's auto-refresh

**Mobile Support**
- React Native example implementation provided
- REST API endpoints for Android (Kotlin/Jetpack Compose) and iOS (Swift/SwiftUI)
- Mobile features include worker control, live monitoring, and push notifications

### Backend Architecture

**FastAPI REST API (backend/api_main.py)**
- Asynchronous Python web framework for high-performance API
- JWT-based authentication with bcrypt password hashing
- CORS middleware configured for mobile app access
- WebSocket support via ConnectionManager for real-time updates
- RESTful endpoints for worker management, pool coordination, and vanity search

**Worker Management System (backend/worker_manager.py)**
- Manages BitCrack and VanitySearch process lifecycle
- Subprocess management for GPU workers
- Worker state tracking: created, running, paused, stopped, completed
- Custom range assignment or pool-based range distribution
- GPU device selection and configuration

**Pool Coordination (backend/pool_manager.py)**
- Range request and assignment system
- Proof-of-work verification using proof addresses
- Deduplication to prevent overlapping work
- Puzzle-specific target address management
- Range tracking and completion monitoring

**Vanity Search Management (backend/vanity_manager.py)**
- VanitySearch process coordination
- Prefix-based address generation
- Case-sensitive/insensitive search options
- Integration with Bitcoin puzzle solving

**SSH Remote Worker Management (backend/ssh_worker.py)**
- Remote GPU worker connections via SSH with AES-128-CBC encryption
- Secure communication using custom SSH configuration (.ssh/config)
- Remote BitCrack and VanitySearch execution
- GPU status monitoring for remote workers (nvidia-smi)
- Worker lifecycle: add, connect, start mining, check status, remove
- Configuration stored in /tmp/ssh_workers.json
- Support for multiple remote GPU servers with different hardware

### Data Layer

**PostgreSQL Database**
- User authentication and account management
- Worker registration and ownership tracking
- Range assignment history
- Performance metrics and analytics
- Schema managed through psycopg2 with manual table creation

**Key Tables:**
- `users` - User accounts with hashed passwords
- `user_workers` - Links users to their workers
- Additional tables for ranges, submissions, and analytics (implied)

### Service Layer Architecture

**API Client Service (services/api_client.py)**
- Integration with btcpuzzle.info API
- Fallback simulation for demo/offline mode
- Session management and authentication headers
- Simulated data generation for testing

**Data Processing (services/data_processor.py)**
- Transforms raw API responses for dashboard consumption
- Calculates derived metrics (completion percentage, scanning rate)
- Caching mechanism with 5-minute timeout

**Real-time Updates (services/realtime_service.py)**
- Simulates WebSocket-like behavior in Streamlit
- Worker status change simulation
- Event tracking and broadcasting

**Notifications (services/notification_service.py)**
- Alert generation for worker events (offline, online, range completed)
- Priority-based notification system (info, warning, error, success)
- Configurable notification preferences

**Analytics (services/analytics_service.py)**
- Worker performance tracking over time
- Historical data retention (last 100 snapshots per worker)
- Performance predictions and trend analysis

### Security Architecture

**Authentication Flow:**
1. User registration with **bcrypt password hashing** (passlib CryptContext)
2. JWT token generation on login with HS256 algorithm
3. Bearer token authentication for API requests
4. HTTPBearer security scheme in FastAPI
5. **WebSocket JWT verification** before connection acceptance

**Security Considerations:**
- Password hashing via passlib with bcrypt (NOT SHA-256)
- Password verification using bcrypt.verify()
- **REQUIRED: SESSION_SECRET or JWT_SECRET_KEY environment variable must be set**
  - Application fails fast if JWT secret is not configured
  - No insecure default values allowed
  - Use cryptographically random secret (min 32 characters)
- WebSocket connections require valid JWT token
- CORS configured for production deployment
- SQL injection protection through parameterized queries
- All authentication endpoints use secure bcrypt hashing

**Important Security Notes:**
- **Replit Auth is DISABLED** - Environment variables (REPLIT_USER, REPL_ID) are server-side and would authenticate all visitors as the owner, causing an authentication bypass vulnerability
- Manual username/password authentication is the only supported method
- Never share or commit SESSION_SECRET to version control

### GPU Worker Architecture

**BitCrack Integration:**
- CUDA-accelerated private key search
- Configurable via BITCRACK_PATH environment variable
- GPU device selection support
- Range-based scanning with start/end parameters

**VanitySearch Integration:**
- OpenCL/CUDA vanity address generation
- Configurable via VANITYSEARCH_PATH environment variable
- Prefix matching with case sensitivity options
- Puzzle number integration for targeted searches

## Recent Changes (October 2025)

### Real-Time Vanity Search & Cloud GPU Features
- Added Vanity Search tab with live progress tracking and search history
- Implemented Cloud Search tab for distributed GPU worker management
- WebSocket endpoint for real-time vanity search updates
- Cloud worker deployment with cost tracking and performance monitoring
- Support for NVIDIA RTX 4090, 3090, A100, H100 GPUs
- Multi-region cloud deployment (US-East, US-West, EU-Central, Asia-Pacific)
- Integrated vanity search with puzzle solving capabilities

### Backend API Implementation
- Created complete FastAPI REST API with 15+ endpoints
- Worker management (create, control, status, list)
- VanitySearch integration API
- Pool coordination with range request/submit
- JWT authentication with bcrypt password hashing
- WebSocket real-time updates with JWT verification
- Mobile-first API design

### Mobile App Support
- **Android**: Complete Kotlin/Jetpack Compose implementation with Retrofit
- **iOS**: Complete Swift/SwiftUI implementation with async/await
- **React Native**: Cross-platform implementation with WebSocket
- Mobile app starter code in `mobile_examples/` directory
- API documentation in `MOBILE_APP_API.md`

### Security Enhancements
- Migrated from SHA-256 to bcrypt for password hashing
- Added JWT validation for WebSocket connections
- Implemented proper password verification flow
- Secure token-based mobile authentication

### SSH Remote Worker Management (Oct 16, 2025)
- Implemented AES-128-CBC encrypted SSH connections for remote GPU workers
- Created `.ssh/config` with custom cipher configuration
- Added 6 new API endpoints for remote worker management:
  - POST /api/ssh/workers/add - Add remote GPU worker
  - POST /api/ssh/workers/{name}/connect - Test SSH connection
  - POST /api/ssh/workers/start-mining - Start remote mining
  - GET /api/ssh/workers/{name}/status - Get worker GPU status
  - GET /api/ssh/workers/list - List all SSH workers
  - DELETE /api/ssh/workers/{name} - Remove worker
- SSH worker configuration stored in /tmp/ssh_workers.json
- Support for remote nvidia-smi GPU monitoring
- Background BitCrack/VanitySearch execution on remote servers

### Bitcoin Results Management
- Created ResultsHandler system for automatic private key collection
- Configured with Bitcoin address: 17KY53Zb7QU3RePErsXSRHG1y5rZb9Rsfw
- Persistent configuration storage in /tmp/bitbill_config.json
- 5 new API endpoints for results management (submit, config, summary, export)
- Optional webhook notifications for found keys

### Real Pool Integration (Oct 16, 2025)
- Integrated with btcpuzzle.info pool for puzzle 68
- Real-time pool statistics display
- Live tracking of:
  - Target Address: 1MVDYgVaSN6iKKEsbzRUAYFrYJadLYZvvZ
  - Prize: 7.2 BTC
  - Active Workers: 3
  - Progress: 0.909564%
  - Pool hash rate and efficiency
- New "Live Pool" dashboard tab
- RealPoolClient for API integration
- Automatic fallback to cached data when API unavailable
- Fixed puzzle address mappings (66, 67, 68, 69, 70)

### Documentation
- Comprehensive API documentation for mobile developers
- Complete deployment guide for Ubuntu/Windows
- Mobile app build instructions for Android/iOS
- Docker deployment configuration
- Production security checklist

## External Dependencies

### Core Services
- **btcpuzzle.info API** - External puzzle data and pool statistics provider
- **PostgreSQL 14+** - Primary database for user data and worker tracking
- **NVIDIA CUDA Toolkit 11.8+** - GPU acceleration for BitCrack workers
- **OpenCL** - Alternative GPU support for AMD cards (VanitySearch)

### Backend Dependencies
- **FastAPI** - Asynchronous web framework for REST API
- **uvicorn** - ASGI server for FastAPI deployment
- **psycopg2** - PostgreSQL database adapter
- **PyJWT** - JWT token generation and validation
- **passlib** - Password hashing with bcrypt
- **python-multipart** - File upload support
- **websockets** - WebSocket protocol implementation

### Frontend Dependencies
- **Streamlit** - Dashboard framework
- **Plotly** - Interactive charting and visualization
- **Pandas** - Data manipulation and processing
- **NumPy** - Numerical computations

### Mobile Dependencies
- **React Native** - Cross-platform mobile framework
- **AsyncStorage** - Mobile local storage
- **Axios** - HTTP client for API requests

### Infrastructure
- **Nginx** - Reverse proxy for production deployment
- **CUDA Toolkit** - NVIDIA GPU computing platform
- **BitCrack binary** - Compiled GPU mining tool
- **VanitySearch binary** - Compiled vanity address generator

### Development Tools
- **Python 3.11+** - Primary development language
- **Node.js** - For React Native mobile development
- **TypeScript** - Type-safe mobile development (optional)

### Deployment Services
- Ubuntu 20.04+ or Windows Server 2019+ hosting
- SSL/TLS certificates for HTTPS
- Domain name and DNS configuration
- Cloud GPU instances (optional)