# Deployment Guide

## Overview

This guide covers various deployment options for the Educational Content Translator, from development to production environments.

## Prerequisites

- Python 3.8+
- 512MB RAM minimum (2GB+ recommended for production)
- 1GB disk space
- Internet connection (for translation APIs)

## Local Development

### Standard Setup
```bash
git clone <repository-url>
cd education_translator
./setup.sh
./start.sh
```

### Manual Setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Production Deployment

### Using Gunicorn (Recommended)

1. **Install Gunicorn**:
```bash
pip install gunicorn
```

2. **Create Gunicorn Configuration**:
```python
# gunicorn.conf.py
bind = "0.0.0.0:5000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 5
preload_app = True
```

3. **Start Application**:
```bash
gunicorn -c gunicorn.conf.py run:app
```

### Using uWSGI

1. **Install uWSGI**:
```bash
pip install uwsgi
```

2. **Create uWSGI Configuration**:
```ini
# uwsgi.ini
[uwsgi]
module = run:app
master = true
processes = 4
socket = /tmp/education_translator.sock
chmod-socket = 666
vacuum = true
die-on-term = true
```

3. **Start Application**:
```bash
uwsgi --ini uwsgi.ini
```

## Reverse Proxy Setup

### Nginx Configuration

```nginx
# /etc/nginx/sites-available/education_translator
server {
    listen 80;
    server_name your-domain.com;
    
    client_max_body_size 10M;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
    
    location /static/ {
        alias /path/to/education_translator/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/education_translator /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Apache Configuration

```apache
# /etc/apache2/sites-available/education_translator.conf
<VirtualHost *:80>
    ServerName your-domain.com
    
    ProxyPass /static/ !
    ProxyPass / http://127.0.0.1:5000/
    ProxyPassReverse / http://127.0.0.1:5000/
    
    Alias /static/ /path/to/education_translator/static/
    <Directory "/path/to/education_translator/static/">
        Require all granted
    </Directory>
    
    LimitRequestBody 10485760
</VirtualHost>
```

## Container Deployment

### Docker

1. **Create Dockerfile**:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

CMD ["gunicorn", "-c", "gunicorn.conf.py", "run:app"]
```

2. **Build and Run**:
```bash
docker build -t education-translator .
docker run -p 5000:5000 education-translator
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
    volumes:
      - ./data:/app/data
    restart: unless-stopped
    
  redis:
    image: redis:alpine
    restart: unless-stopped
    
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - app
    restart: unless-stopped
```

## Cloud Deployment

### Heroku

1. **Prepare for Heroku**:
```bash
# Create Procfile
echo "web: gunicorn run:app" > Procfile

# Create runtime.txt
echo "python-3.9.16" > runtime.txt
```

2. **Deploy**:
```bash
heroku create your-app-name
git push heroku main
heroku open
```

3. **Configure Environment**:
```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key
```

### AWS EC2

1. **Launch EC2 Instance**:
   - Ubuntu 20.04 LTS
   - t2.micro or larger
   - Configure security groups (ports 22, 80, 443)

2. **Setup Server**:
```bash
# Connect to instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3-pip nginx git -y

# Clone and setup application
git clone <repository-url>
cd education_translator
./setup.sh
```

3. **Configure Systemd Service**:
```ini
# /etc/systemd/system/education_translator.service
[Unit]
Description=Educational Content Translator
After=network.target

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/home/ubuntu/education_translator
Environment=PATH=/home/ubuntu/education_translator/venv/bin
ExecStart=/home/ubuntu/education_translator/venv/bin/gunicorn --bind 0.0.0.0:5000 run:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable education_translator
sudo systemctl start education_translator
```

### Google Cloud Platform

1. **Create App Engine app.yaml**:
```yaml
runtime: python39

env_variables:
  FLASK_ENV: production
  SECRET_KEY: your-secret-key

automatic_scaling:
  min_instances: 1
  max_instances: 10
```

2. **Deploy**:
```bash
gcloud app deploy
gcloud app browse
```

### Azure App Service

1. **Create deployment script**:
```bash
# Deploy to Azure
az webapp up --sku B1 --name your-app-name
```

2. **Configure environment**:
```bash
az webapp config appsettings set --name your-app-name \
  --settings FLASK_ENV=production SECRET_KEY=your-secret-key
```

## SSL/HTTPS Setup

### Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Manual SSL Certificate

```nginx
# Updated Nginx configuration with SSL
server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # Rest of configuration...
}

server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

## Monitoring and Logging

### Application Logging

```python
# Add to run.py
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
```

### System Monitoring

1. **Install monitoring tools**:
```bash
sudo apt install htop iotop nethogs
```

2. **Setup log rotation**:
```bash
# /etc/logrotate.d/education_translator
/path/to/education_translator/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    notifempty
    create 644 ubuntu ubuntu
    postrotate
        systemctl reload education_translator
    endscript
}
```

## Performance Optimization

### Application Level

1. **Enable caching**:
```python
# Add Redis caching
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@cache.memoize(timeout=300)
def translate_text_cached(text, language):
    return translate_text(text, language)
```

2. **Database optimization** (if using databases):
```python
# Connection pooling
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

### Server Level

1. **Nginx optimizations**:
```nginx
# Add to http block
gzip on;
gzip_vary on;
gzip_types text/plain text/css application/json application/javascript;

# Add caching
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

2. **System optimizations**:
```bash
# Increase file limits
echo "* soft nofile 65536" >> /etc/security/limits.conf
echo "* hard nofile 65536" >> /etc/security/limits.conf

# Optimize kernel parameters
echo "net.core.somaxconn = 1024" >> /etc/sysctl.conf
echo "net.ipv4.tcp_max_syn_backlog = 1024" >> /etc/sysctl.conf
```

## Backup and Recovery

### Database Backup (if applicable)

```bash
# Automated backup script
#!/bin/bash
BACKUP_DIR="/var/backups/education_translator"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup application data
tar -czf $BACKUP_DIR/app_$DATE.tar.gz /path/to/education_translator

# Keep only last 7 days of backups
find $BACKUP_DIR -name "app_*.tar.gz" -mtime +7 -delete
```

### Disaster Recovery

1. **Create recovery documentation**
2. **Test backup restoration procedures**
3. **Maintain infrastructure as code**
4. **Document dependencies and configurations**

## Security Considerations

### Application Security

```python
# Environment variables for secrets
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-production'
    # Add other security configurations
```

### Server Security

```bash
# Basic server hardening
sudo ufw enable
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443

# Disable root login
sudo sed -i 's/PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
sudo systemctl restart ssh

# Regular updates
sudo apt update && sudo apt upgrade -y
```

## Troubleshooting

### Common Issues

1. **Port already in use**:
```bash
sudo lsof -i :5000
sudo kill -9 <PID>
```

2. **Permission issues**:
```bash
sudo chown -R ubuntu:ubuntu /path/to/education_translator
sudo chmod +x setup.sh start.sh
```

3. **Memory issues**:
```bash
# Monitor memory usage
free -h
# Check swap
sudo swapon --show
```

4. **Dependency conflicts**:
```bash
pip list --outdated
pip install --upgrade package-name
```

### Log Analysis

```bash
# Application logs
tail -f /path/to/education_translator/logs/app.log

# System logs
sudo journalctl -u education_translator -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```