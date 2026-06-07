# Deployment Guide - Arrhythmia Detection System

## Table of Contents
1. [Development Setup](#development-setup)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Security](#security)
6. [Monitoring](#monitoring)

---

## Development Setup

### Local Development

```bash
# 1. Clone repository and navigate
cd "Arrhythmia Detection"

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
cd backend
pip install -r requirements.txt

# 4. Run development server
python app.py
```

### Development Configuration
Create `.env` file in backend folder:
```
FLASK_ENV=development
FLASK_DEBUG=True
API_PORT=5000
MODEL_PATH=../models/arrhythmia_model.h5
```

---

## Production Deployment

### Using Gunicorn (Recommended)

1. **Install Gunicorn**
```bash
pip install gunicorn
```

2. **Create WSGI entry point** (`wsgi.py`)
```python
from app import app

if __name__ == "__main__":
    app.run()
```

3. **Run with Gunicorn**
```bash
# Basic setup
gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app

# Production setup with workers
gunicorn -w 8 -b 0.0.0.0:5000 -t 120 --max-requests 1000 wsgi:app
```

4. **Configure with systemd** (Linux)

Create `/etc/systemd/system/arrhythmia.service`:
```ini
[Unit]
Description=Arrhythmia Detection API
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/backend
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 wsgi:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable arrhythmia
sudo systemctl start arrhythmia
```

### Using nginx as Reverse Proxy

1. **Install nginx**
```bash
# Ubuntu/Debian
sudo apt-get install nginx

# macOS
brew install nginx
```

2. **Configure nginx** (`/etc/nginx/sites-available/arrhythmia`)
```nginx
upstream arrhythmia {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL configuration
    ssl_certificate /etc/ssl/certs/your-cert.crt;
    ssl_certificate_key /etc/ssl/private/your-key.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Logging
    access_log /var/log/nginx/arrhythmia_access.log;
    error_log /var/log/nginx/arrhythmia_error.log;

    # Location configurations
    location / {
        proxy_pass http://arrhythmia;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
        proxy_request_buffering off;
    }

    location /api/ {
        proxy_pass http://arrhythmia;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # CORS headers (if needed)
        add_header Access-Control-Allow-Origin * always;
        add_header Access-Control-Allow-Methods "GET, POST, OPTIONS" always;
        
        # Timeout for long-running predictions
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }
}
```

3. **Enable site**
```bash
sudo ln -s /etc/nginx/sites-available/arrhythmia /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl restart nginx
```

---

## Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ .
COPY frontend/ ../frontend/
COPY models/ ../models/

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/api/health || exit 1

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "120", "app:app"]
```

### Create docker-compose.yml

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - TF_CPP_MIN_LOG_LEVEL=3
    volumes:
      - ./models:/app/../models
      - ./data:/app/../data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on:
      - api
    restart: unless-stopped
```

### Build and Run

```bash
# Build images
docker-compose build

# Run containers
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop containers
docker-compose down
```

---

## Cloud Deployment

### AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.9 arrhythmia-app

# Create environment
eb create production

# Deploy
eb deploy

# Monitor
eb logs
eb status
```

### Google Cloud Run

```bash
# Create Cloud Run service
gcloud run deploy arrhythmia-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --port 5000 \
  --memory 4Gi \
  --timeout 3600

# View logs
gcloud run logs read arrhythmia-api
```

### Azure App Service

```bash
# Create resource group
az group create --name arrhythmia-rg --location eastus

# Create app service plan
az appservice plan create --name arrhythmia-plan \
  --resource-group arrhythmia-rg --sku B3

# Deploy using Git
git remote add azure <your-azure-git-url>
git push azure main
```

---

## Security

### API Security

1. **API Keys** - Add authentication
```python
from functools import wraps
import os

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        valid_key = os.environ.get('API_KEY')
        
        if not api_key or api_key != valid_key:
            return jsonify({'error': 'Invalid API key'}), 401
        
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/predict', methods=['POST'])
@require_api_key
def predict():
    # prediction logic
```

2. **HTTPS** - Use SSL/TLS certificates
```bash
# Let's Encrypt with Certbot
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com
```

3. **Rate Limiting**
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/predict', methods=['POST'])
@limiter.limit("10 per minute")
def predict():
    pass
```

4. **Input Validation**
```python
def validate_ecg_data(data):
    if not isinstance(data, dict):
        raise ValueError("Data must be a dictionary")
    
    if 'ecg_data' not in data:
        raise ValueError("Missing ecg_data field")
    
    ecg = data['ecg_data']
    if not isinstance(ecg, list) or len(ecg) != 12:
        raise ValueError("ECG data must contain 12 leads")
    
    return True
```

### Data Security

```python
import hashlib
import secrets

def hash_sensitive_data(data):
    """Hash sensitive patient data"""
    salt = secrets.token_hex(16)
    hash_obj = hashlib.pbkdf2_hmac('sha256', data.encode(), salt.encode(), 100000)
    return salt + hash_obj.hex()

def encrypt_data(data, key):
    """Encrypt sensitive data"""
    from cryptography.fernet import Fernet
    cipher = Fernet(key)
    return cipher.encrypt(data.encode())
```

---

## Monitoring and Logging

### Application Logging

```python
import logging
from logging.handlers import RotatingFileHandler

# Create logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# File handler with rotation
handler = RotatingFileHandler('../logs/app.log', maxBytes=10485760, backupCount=10)
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

logger.addHandler(handler)
```

### Monitoring with Prometheus

```python
from prometheus_client import Counter, Histogram, start_http_server
import time

# Metrics
prediction_count = Counter('predictions_total', 'Total predictions')
prediction_latency = Histogram('prediction_latency_seconds', 'Prediction latency')

@app.route('/api/predict', methods=['POST'])
def predict():
    start = time.time()
    
    # prediction logic
    
    latency = time.time() - start
    prediction_count.inc()
    prediction_latency.observe(latency)
    
    return result
```

### Health Checks

```bash
# Create health check script
#!/bin/bash
curl -f http://localhost:5000/api/health || exit 1
```

---

## Performance Optimization

### Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/model-info')
@cache.cached(timeout=3600)  # Cache for 1 hour
def get_model_info():
    return model_info
```

### Load Balancing

```nginx
upstream arrhythmia_backend {
    least_conn;  # Use least connections algorithm
    server api1:5000 weight=1;
    server api2:5000 weight=1;
    server api3:5000 weight=1;
}

server {
    location /api/ {
        proxy_pass http://arrhythmia_backend;
    }
}
```

---

## Maintenance

### Database Backups
```bash
# Daily backup
0 2 * * * /path/to/backup.sh
```

### Log Rotation
```bash
# Logrotate configuration
/var/log/arrhythmia/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
}
```

### Model Updates
```bash
# Versioning system
models/
├── arrhythmia_model_v1.0.h5
├── arrhythmia_model_v1.1.h5
└── arrhythmia_model_v1.2.h5  (current)
```

---

## Troubleshooting

### High CPU Usage
```bash
# Check processes
top -p $(pgrep -f gunicorn)

# Solution: Increase workers or optimize model
```

### Out of Memory
```bash
# Check memory usage
free -h
ps aux | grep python

# Solution: Reduce batch size, use lightweight model
```

### Slow Predictions
```bash
# Enable GPU
export CUDA_VISIBLE_DEVICES=0
export TF_CPP_MIN_LOG_LEVEL=0

# Check GPU usage
nvidia-smi
```

---

## Checklist for Production

- [ ] Environment variables configured
- [ ] SSL/TLS certificate installed
- [ ] API keys generated and secured
- [ ] Rate limiting enabled
- [ ] Input validation implemented
- [ ] Logging configured
- [ ] Health checks working
- [ ] Backups scheduled
- [ ] Monitoring tools set up
- [ ] Documentation updated
- [ ] Security audit completed
- [ ] Load testing performed
- [ ] Disaster recovery plan ready
- [ ] Team training completed

---

For more information, refer to README.md and QUICKSTART.md
