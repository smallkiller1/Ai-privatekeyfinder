# BitCrack Randomiser Deployment Guide

## System Requirements

### Backend Server
- **OS:** Ubuntu 20.04+ or Windows Server 2019+
- **CPU:** 8+ cores recommended
- **RAM:** 16GB+ recommended
- **GPU:** NVIDIA GPU with CUDA support (for BitCrack) OR AMD GPU with OpenCL (for VanitySearch)
- **Storage:** 50GB+ SSD

### Software Requirements
- Python 3.11+
- CUDA Toolkit 11.8+ (for NVIDIA GPUs)
- PostgreSQL 14+
- Nginx (for reverse proxy)

## Installation Steps

### 1. Install Dependencies

**Ubuntu:**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3.11 python3.11-venv python3-pip -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Install NVIDIA drivers and CUDA (if using NVIDIA GPU)
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2004/x86_64/cuda-ubuntu2004.pin
sudo mv cuda-ubuntu2004.pin /etc/apt/preferences.d/cuda-repository-pin-600
wget https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda-repo-ubuntu2004-11-8-local_11.8.0-520.61.05-1_amd64.deb
sudo dpkg -i cuda-repo-ubuntu2004-11-8-local_11.8.0-520.61.05-1_amd64.deb
sudo cp /var/cuda-repo-ubuntu2004-11-8-local/cuda-*-keyring.gpg /usr/share/keyrings/
sudo apt-get update
sudo apt-get -y install cuda

# Install Nginx
sudo apt install nginx -y
```

### 2. Setup BitCrack & VanitySearch

```bash
# Create application directory
sudo mkdir -p /app/bitcrack
sudo mkdir -p /app/vanitysearch

# Download BitCrack
cd /app/bitcrack
wget https://github.com/brichard19/BitCrack/releases/latest/download/BitCrack-linux-x64.tar.gz
tar -xzf BitCrack-linux-x64.tar.gz

# Download VanitySearch
cd /app/vanitysearch
wget https://github.com/ilkerccom/VanitySearch/releases/latest/download/VanitySearch-linux-x64
chmod +x VanitySearch-linux-x64

# Set permissions
sudo chown -R $USER:$USER /app
```

### 3. Setup Python Backend

```bash
# Clone repository
git clone https://github.com/yourusername/bitcrack-randomiser.git
cd bitcrack-randomiser

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Database

```bash
# Access PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE DATABASE bitcrack_pool;
CREATE USER bitcrack_admin WITH PASSWORD 'your-secure-password';
GRANT ALL PRIVILEGES ON DATABASE bitcrack_pool TO bitcrack_admin;
\q

# Set environment variables
export DATABASE_URL="postgresql://bitcrack_admin:your-secure-password@localhost/bitcrack_pool"
export JWT_SECRET_KEY="your-super-secret-jwt-key-change-this"
export BITCRACK_PATH="/app/bitcrack/cuBitCrack"
export VANITYSEARCH_PATH="/app/vanitysearch/VanitySearch-linux-x64"
```

### 5. Run Backend API

```bash
# Development
uvicorn backend.api_main:app --host 0.0.0.0 --port 8000 --reload

# Production (with Gunicorn)
pip install gunicorn
gunicorn backend.api_main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 6. Configure Nginx

Create `/etc/nginx/sites-available/bitcrack-api`:

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket support
    location /ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_set_header Host $host;
    }
}
```

Enable site and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/bitcrack-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 7. Setup SSL with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d api.yourdomain.com
```

### 8. Create Systemd Service

Create `/etc/systemd/system/bitcrack-api.service`:

```ini
[Unit]
Description=BitCrack Randomiser API
After=network.target postgresql.service

[Service]
Type=notify
User=www-data
WorkingDirectory=/app/bitcrack-randomiser
Environment="DATABASE_URL=postgresql://bitcrack_admin:password@localhost/bitcrack_pool"
Environment="JWT_SECRET_KEY=your-secret-key"
Environment="BITCRACK_PATH=/app/bitcrack/cuBitCrack"
Environment="VANITYSEARCH_PATH=/app/vanitysearch/VanitySearch-linux-x64"
ExecStart=/app/bitcrack-randomiser/venv/bin/gunicorn backend.api_main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 127.0.0.1:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable bitcrack-api
sudo systemctl start bitcrack-api
sudo systemctl status bitcrack-api
```

## Mobile App Deployment

### Android (APK)

1. **Setup Android Studio**
2. **Create project** with Kotlin/Java
3. **Implement API client** (see MOBILE_APP_API.md)
4. **Build APK:**
   ```bash
   ./gradlew assembleRelease
   ```
5. **Sign APK** with keystore
6. **Distribute** via Google Play or direct download

### iOS

1. **Setup Xcode**
2. **Create project** with Swift/SwiftUI
3. **Implement API client** (see MOBILE_APP_API.md)
4. **Build IPA:**
   ```bash
   xcodebuild -scheme YourApp -archivePath ./build/YourApp.xcarchive archive
   xcodebuild -exportArchive -archivePath ./build/YourApp.xcarchive -exportPath ./build -exportOptionsPlist ExportOptions.plist
   ```
5. **Submit to App Store**

## Docker Deployment (Alternative)

Create `Dockerfile`:
```dockerfile
FROM nvidia/cuda:11.8.0-base-ubuntu20.04

RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "backend.api_main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Run with Docker:
```bash
docker build -t bitcrack-api .
docker run -d -p 8000:8000 --gpus all \
  -e DATABASE_URL="postgresql://..." \
  -e JWT_SECRET_KEY="..." \
  bitcrack-api
```

## Monitoring & Maintenance

### Log Management
```bash
# View logs
sudo journalctl -u bitcrack-api -f

# Rotate logs
sudo logrotate -f /etc/logrotate.d/bitcrack-api
```

### Database Backup
```bash
# Backup
pg_dump bitcrack_pool > backup_$(date +%Y%m%d).sql

# Restore
psql bitcrack_pool < backup_20250101.sql
```

### Performance Monitoring
```bash
# Install monitoring tools
pip install prometheus-client grafana-client

# Monitor API
curl http://localhost:8000/metrics
```

## Security Checklist

- [ ] Change all default passwords
- [ ] Use strong JWT secret key
- [ ] Enable firewall (ufw)
- [ ] Configure fail2ban
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Implement rate limiting
- [ ] Use HTTPS only
- [ ] Regular backups
- [ ] Monitor GPU temperatures

## Troubleshooting

### GPU Not Detected
```bash
# Check NVIDIA
nvidia-smi

# Check CUDA
nvcc --version

# Reinstall drivers if needed
sudo apt purge nvidia-*
sudo apt install nvidia-driver-520
```

### Database Connection Issues
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -h localhost -U bitcrack_admin -d bitcrack_pool
```

### API Not Responding
```bash
# Check service status
sudo systemctl status bitcrack-api

# Check logs
sudo journalctl -u bitcrack-api -n 100

# Restart service
sudo systemctl restart bitcrack-api
```

## Production Optimization

1. **Enable caching** (Redis)
2. **Setup CDN** for static assets
3. **Load balancing** for multiple workers
4. **Database connection pooling**
5. **API response compression**
6. **WebSocket clustering**

## Support

- Documentation: https://docs.btcpuzzle.info
- GitHub Issues: https://github.com/bitcrackrandomiser/issues
- Telegram: @bitcrackrandomiser
