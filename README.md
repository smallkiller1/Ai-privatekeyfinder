# BitCrack Randomiser - Bitcoin Puzzle Solver

Complete Bitcoin puzzle solving platform with GPU mining support, pool coordination, and mobile app availability.

## 🚀 Features

### Core Capabilities
- **BitCrack Integration** - CUDA-accelerated private key search for Bitcoin puzzles
- **VanitySearch Support** - Generate custom Bitcoin addresses with specific prefixes
- **Pool Coordination** - Distributed range scanning with proof-of-work verification
- **User Authentication** - Secure account system with JWT tokens
- **Real-time Monitoring** - WebSocket updates for live worker status
- **Mobile Apps** - Full API for Android (APK) and iOS applications

### Dashboard Features
- 📊 Live pool statistics and analytics
- 👥 Worker management and monitoring
- 🎯 Puzzle progress tracking
- 🏆 Global leaderboard
- 📈 Historical performance graphs
- 🔔 Real-time notifications
- 🎨 Bitcoin-themed dark mode UI

## 📱 Mobile Apps

### Platforms Supported
- **Android** - Native Kotlin/Jetpack Compose
- **iOS** - Native Swift/SwiftUI
- **React Native** - Cross-platform solution

### Mobile Features
- Remote worker control (start/stop/pause/resume)
- Live worker monitoring with WebSocket updates
- Push notifications for discoveries
- Pool statistics and leaderboard
- Vanity address search
- Secure authentication

## 🏗️ Architecture

```
┌─────────────────┐
│  Mobile Apps    │
│ (Android/iOS)   │
└────────┬────────┘
         │
         ↓ REST API / WebSocket
┌─────────────────┐
│  FastAPI Backend│
│   (Port 8000)   │
└────────┬────────┘
         │
    ┌────┴────┐
    ↓         ↓
┌────────┐  ┌───────────────┐
│  GPU   │  │  PostgreSQL   │
│ Server │  │   Database    │
└────────┘  └───────────────┘
```

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- NVIDIA GPU with CUDA 11.8+ (for BitCrack)
- OR AMD GPU with OpenCL (for VanitySearch)

### Quick Start

1. **Clone Repository**
```bash
git clone https://github.com/yourusername/bitcrack-randomiser.git
cd bitcrack-randomiser
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup Database**
```bash
# PostgreSQL will be created automatically on first run
export DATABASE_URL="postgresql://user:password@localhost/bitcrack_pool"
```

4. **Configure Environment**
```bash
export JWT_SECRET_KEY="your-secret-key"
export BITCRACK_PATH="/path/to/cuBitCrack"
export VANITYSEARCH_PATH="/path/to/vanitysearch"
```

5. **Run Applications**
```bash
# Start Streamlit Dashboard (Frontend)
streamlit run app.py --server.port 5000

# Start FastAPI Backend (API)
uvicorn backend.api_main:app --host 0.0.0.0 --port 8000
```

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Worker Management
- `POST /api/workers/create` - Create new worker
- `POST /api/workers/control` - Control worker (start/stop/pause/resume)
- `GET /api/workers/list` - Get all user workers
- `GET /api/workers/{id}/status` - Get worker status

### VanitySearch
- `POST /api/vanity/search` - Start vanity address search
- `GET /api/vanity/results/{id}` - Get search results

### Pool & Stats
- `POST /api/pool/request-range` - Request range from pool
- `POST /api/pool/submit-range` - Submit completed range
- `GET /api/stats/pool` - Get pool statistics
- `GET /api/stats/user` - Get user statistics
- `GET /api/leaderboard` - Get global leaderboard

### WebSocket
- `WS /ws/updates/{token}` - Real-time worker updates

## 📱 Mobile App Development

### Android Setup
```kotlin
// See mobile_examples/android/BitCrackAPI.kt
// Complete implementation with Retrofit, Jetpack Compose, and WebSocket
```

### iOS Setup
```swift
// See mobile_examples/ios/BitCrackAPI.swift
// Complete implementation with URLSession, SwiftUI, and WebSocket
```

### React Native Setup
```javascript
// See mobile_examples/react_native/App.js
// Complete cross-platform implementation
```

## 🔐 Security

- **JWT Authentication** - Secure token-based auth
- **Password Hashing** - SHA-256 password encryption
- **HTTPS Required** - SSL/TLS in production
- **Rate Limiting** - API throttling
- **Input Validation** - Server-side validation
- **Secure Storage** - Keychain/KeyStore for tokens

## 🎯 Puzzle Information

### Supported Puzzles
| Puzzle | Bits | Range | Prize | Status |
|--------|------|-------|-------|--------|
| 66 | 66 | 2^65 to 2^66-1 | Solved | ✅ |
| 67 | 67 | 2^66 to 2^67-1 | Solved | ✅ |
| 68 | 68 | 2^67 to 2^68-1 | Active | 🔄 |
| 69 | 69 | 2^68 to 2^69-1 | Active | 🔄 |
| 72 | 72 | 2^71 to 2^72-1 | Active | 🔄 |

### How It Works
1. Request a range from the pool
2. BitCrack scans the range for target address
3. Submit proof keys for verification
4. Earn contribution points
5. If match found, claim the prize!

## 🚀 Deployment

### Production Server
See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for complete deployment instructions:
- Ubuntu/Windows Server setup
- NVIDIA CUDA installation
- Nginx reverse proxy
- SSL/TLS certificates
- Systemd service configuration
- Database optimization
- Monitoring setup

### Mobile App Deployment
- **Android**: Build APK with `./gradlew assembleRelease`, sign, and distribute
- **iOS**: Build IPA with Xcode, submit to App Store
- **React Native**: Build for both platforms

## 📊 Performance

### Expected Hash Rates
- **RTX 4090**: ~8,000 MH/s
- **RTX 3090**: ~5,500 MH/s
- **RTX 3080**: ~4,200 MH/s
- **RTX 3070**: ~3,000 MH/s

### Pool Statistics (Example)
- Total Workers: 2,458
- Combined Hash Rate: 12.5 TH/s
- Ranges Scanned: 50M / 134M
- Active Puzzles: 68, 69, 72

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## ⚠️ Disclaimer

- **Educational Purpose**: This software is for educational and research purposes
- **No Guarantees**: No guarantee of finding puzzle solutions
- **GPU Intensive**: Requires significant computational resources
- **Electricity Costs**: Consider power consumption costs
- **Legal Compliance**: Ensure compliance with local regulations

## 🔗 Links

- **Documentation**: [MOBILE_APP_API.md](MOBILE_APP_API.md)
- **Deployment**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- **BitCrack**: https://github.com/brichard19/BitCrack
- **VanitySearch**: https://github.com/JeanLucPons/VanitySearch
- **Bitcoin Puzzle**: https://privatekeys.pw/puzzles/bitcoin-puzzle-tx

## 📞 Support

- **Issues**: GitHub Issues
- **Telegram**: @bitcrackrandomiser
- **Email**: support@btcpuzzle.info

## 🙏 Acknowledgments

- BitCrack by brichard19
- VanitySearch by JeanLucPons
- Bitcoin Puzzle community
- All contributors

---

**Happy Hunting! 🎯💎**
