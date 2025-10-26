# Deployment Guide - Evidence Management System

Complete guide for deploying the Evidence Management System to production.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Pre-Deployment Checklist](#pre-deployment-checklist)
3. [Deployment Methods](#deployment-methods)
4. [Configuration](#configuration)
5. [Database Setup](#database-setup)
6. [SSL/HTTPS Setup](#sslhttps-setup)
7. [Post-Deployment](#post-deployment)
8. [Monitoring & Maintenance](#monitoring--maintenance)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Server Requirements

**Minimum Specifications**:
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Storage**: 50 GB (+ evidence storage needs)
- **OS**: Linux (Ubuntu 22.04 LTS recommended)

**Software**:
- Docker Engine 20.10+
- Docker Compose 2.0+
- Git
- Nginx (for reverse proxy)
- Certbot (for SSL)

### Domain & DNS
- Domain name pointing to server IP
- SSL certificate (Let's Encrypt recommended)

---

## Pre-Deployment Checklist

### 1. Environment Configuration

Create production `.env` file:

```bash
# Copy example
cp .env.example .env

# Edit with production values
nano .env
```

**Required Changes**:

```bash
# CRITICAL: Generate new secret key
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")

# Production settings
ENVIRONMENT=production
DEBUG=false

# Database (strong password)
DATABASE_URL=postgresql+asyncpg://ems_user:STRONG_PASSWORD@db:5432/ems_prod

# CORS (your actual domain)
CORS_ORIGINS=https://ems.yourcompany.com

# SSO (if enabled)
SSO_ENABLED=true
SSO_REDIRECT_URI_GOOGLE=https://ems.yourcompany.com/api/auth/google/callback
SSO_REDIRECT_URI_OKTA=https://ems.yourcompany.com/api/auth/okta/callback
```

### 2. Security Review

Run security checklist:

```bash
# Check for .env in gitignore
grep "^.env$" .gitignore

# Verify no secrets in code
grep -r "password\|secret\|key" app/ --exclude-dir=__pycache__ | grep -v "\.py:"

# Check file permissions
chmod 600 .env
chmod 755 app/
```

### 3. Code Preparation

```bash
# Pull latest code
git pull origin main

# Verify dependencies
pip install -r requirements.txt --dry-run

# Run syntax checks
python3 -m py_compile app/**/*.py
```

---

## Deployment Methods

### Method 1: Docker Compose (Recommended)

Simplest method for single-server deployments.

#### Step 1: Install Docker

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose
sudo apt install docker-compose-plugin
```

#### Step 2: Clone Repository

```bash
# Clone repo
git clone https://github.com/yourcompany/ems.git
cd ems

# Create data directory
mkdir -p data/evidence
chmod 755 data/
```

#### Step 3: Configure Environment

```bash
# Create .env from example
cp .env.example .env

# Edit with production values
nano .env
```

#### Step 4: Deploy

```bash
# Build and start containers
docker compose up -d --build

# Verify containers running
docker compose ps

# Check logs
docker compose logs -f app
```

#### Step 5: Create First Admin User

```bash
# Access application
curl https://your-domain.com/register

# Or use API directly
curl -X POST https://your-domain.com/api/auth/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=admin@yourcompany.com&password=SecurePassword123"
```

---

### Method 2: Docker Swarm (High Availability)

For multi-server deployments with load balancing.

#### Initialize Swarm

```bash
# On manager node
docker swarm init --advertise-addr <MANAGER-IP>

# On worker nodes (copy token from above)
docker swarm join --token <TOKEN> <MANAGER-IP>:2377
```

#### Create Docker Stack

Create `docker-stack.yml`:

```yaml
version: '3.8'

services:
  app:
    image: ems-app:latest
    deploy:
      replicas: 3
      restart_policy:
        condition: on-failure
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - SECRET_KEY=${SECRET_KEY}
    networks:
      - ems-network
    volumes:
      - ems-data:/app/data

  db:
    image: postgres:15-alpine
    deploy:
      placement:
        constraints:
          - node.role == manager
    environment:
      - POSTGRES_USER=ems_user
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=ems_prod
    volumes:
      - db-data:/var/lib/postgresql/data
    networks:
      - ems-network

volumes:
  ems-data:
  db-data:

networks:
  ems-network:
    driver: overlay
```

#### Deploy Stack

```bash
# Deploy
docker stack deploy -c docker-stack.yml ems

# Verify
docker stack services ems
docker service logs ems_app
```

---

## Configuration

### Nginx Reverse Proxy

Create `/etc/nginx/sites-available/ems`:

```nginx
upstream ems_backend {
    server localhost:8000;
}

server {
    listen 80;
    server_name ems.yourcompany.com;

    # Redirect HTTP to HTTPS
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name ems.yourcompany.com;

    # SSL Configuration (managed by Certbot)
    ssl_certificate /etc/letsencrypt/live/ems.yourcompany.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/ems.yourcompany.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # File Upload Size
    client_max_body_size 25M;

    # Proxy Configuration
    location / {
        proxy_pass http://ems_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Static files (if served separately)
    location /static/ {
        alias /var/www/ems/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Error pages
    error_page 502 503 504 /50x.html;
    location = /50x.html {
        root /usr/share/nginx/html;
    }
}
```

Enable and restart Nginx:

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/ems /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

---

## Database Setup

### Option 1: Dockerized PostgreSQL (Default)

Already configured in `docker-compose.yml`. Data persists in `./data` directory.

**Backup**:
```bash
docker compose exec db pg_dump -U postgres ems > backup_$(date +%Y%m%d).sql
```

**Restore**:
```bash
docker compose exec -T db psql -U postgres ems < backup_20250101.sql
```

### Option 2: External PostgreSQL

For managed database (AWS RDS, Azure Database, etc.):

1. **Create Database**:
```sql
CREATE DATABASE ems_prod;
CREATE USER ems_user WITH ENCRYPTED PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON DATABASE ems_prod TO ems_user;
```

2. **Update .env**:
```bash
DATABASE_URL=postgresql+asyncpg://ems_user:password@db.example.com:5432/ems_prod
```

3. **Update docker-compose.yml**:
```yaml
services:
  app:
    # ... other config
    environment:
      - DATABASE_URL=${DATABASE_URL}
  # Remove 'db' service entirely
```

---

## SSL/HTTPS Setup

### Using Let's Encrypt (Free)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d ems.yourcompany.com

# Auto-renewal (already configured)
sudo certbot renew --dry-run

# Verify auto-renewal cron job
sudo systemctl status certbot.timer
```

### Manual Certificate

If using purchased SSL certificate:

1. Place certificates:
```bash
sudo cp yoursite.crt /etc/ssl/certs/
sudo cp yoursite.key /etc/ssl/private/
```

2. Update Nginx config:
```nginx
ssl_certificate /etc/ssl/certs/yoursite.crt;
ssl_certificate_key /etc/ssl/private/yoursite.key;
```

---

## Post-Deployment

### 1. Health Check

```bash
# Check application health
curl https://ems.yourcompany.com/api/auth/me

# Should return 401 (unauthorized) - means API is working

# Check database connection
docker compose logs app | grep "Database initialized"
```

### 2. Create First Admin

```bash
# Register first user (becomes admin automatically)
curl -X POST https://ems.yourcompany.com/api/auth/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=admin@company.com&password=SecurePassword123"
```

### 3. Verify SSO (if enabled)

```bash
# Test Google SSO endpoint
curl https://ems.yourcompany.com/api/auth/google

# Should return authorization URL
```

### 4. Test Evidence Upload

1. Login as admin
2. Create project
3. Create product
4. Create component
5. Upload test evidence file
6. Verify file appears and is downloadable

---

## Monitoring & Maintenance

### Application Logs

```bash
# View real-time logs
docker compose logs -f app

# Last 100 lines
docker compose logs --tail=100 app

# Search logs
docker compose logs app | grep ERROR
```

### Database Monitoring

```bash
# Connect to database
docker compose exec db psql -U postgres ems

# Check table sizes
SELECT
    table_name,
    pg_size_pretty(pg_total_relation_size(table_name::regclass)) AS size
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY pg_total_relation_size(table_name::regclass) DESC;

# Active connections
SELECT count(*) FROM pg_stat_activity WHERE state = 'active';
```

### Disk Space Monitoring

```bash
# Check evidence directory size
du -sh data/evidence/

# Check database size
docker compose exec db du -sh /var/lib/postgresql/data

# System disk usage
df -h
```

### Automated Backups

Create backup script `/usr/local/bin/ems-backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backups/ems"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
docker compose exec -T db pg_dump -U postgres ems | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Backup evidence files
tar -czf $BACKUP_DIR/evidence_$DATE.tar.gz data/evidence/

# Keep only last 7 days
find $BACKUP_DIR -type f -mtime +7 -delete

echo "Backup completed: $DATE"
```

Make executable and add to crontab:

```bash
chmod +x /usr/local/bin/ems-backup.sh

# Run daily at 2 AM
crontab -e
# Add: 0 2 * * * /usr/local/bin/ems-backup.sh >> /var/log/ems-backup.log 2>&1
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs app

# Common issues:
# 1. Database not ready
#    Solution: Wait 10 seconds, database is initializing

# 2. Port already in use
docker ps -a  # Check what's using port 8000
sudo netstat -tulpn | grep :8000

# 3. Environment variable missing
docker compose config  # Validates docker-compose.yml
```

### Database Connection Errors

```bash
# Check database is running
docker compose ps db

# Verify connection string
docker compose exec app env | grep DATABASE_URL

# Test connection
docker compose exec db psql -U postgres ems -c "SELECT 1;"
```

### SSL Certificate Issues

```bash
# Test SSL
curl -vI https://ems.yourcompany.com

# Renew certificate
sudo certbot renew --force-renewal

# Check Nginx config
sudo nginx -t
```

### Application Performance Issues

```bash
# Check resource usage
docker stats

# If memory high, increase limits in docker-compose.yml:
services:
  app:
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
```

### File Upload Failures

```bash
# Check evidence directory permissions
ls -la data/evidence/

# Fix permissions
chmod 755 data/evidence/
chown -R 1000:1000 data/evidence/  # Match Docker user

# Check disk space
df -h
```

---

## Update Procedure

### Rolling Update (Zero Downtime)

```bash
# 1. Pull latest code
git pull origin main

# 2. Build new image (don't restart yet)
docker compose build app

# 3. Test build
docker compose run --rm app python -c "from app.main import app; print('OK')"

# 4. Update with minimal downtime
docker compose up -d --build --no-deps app

# 5. Verify
docker compose ps
docker compose logs --tail=50 app
```

### Database Migration

If schema changes are needed:

```bash
# Backup first!
docker compose exec db pg_dump -U postgres ems > pre_migration_backup.sql

# Run migration
docker compose exec app alembic upgrade head

# Verify
docker compose exec app python -c "from app.database import init_db; init_db()"
```

---

## Scaling

### Horizontal Scaling

Update `docker-compose.yml`:

```yaml
services:
  app:
    deploy:
      replicas: 3  # Run 3 instances
```

Add load balancer (Nginx):

```nginx
upstream ems_backend {
    least_conn;
    server app1:8000;
    server app2:8000;
    server app3:8000;
}
```

### Vertical Scaling

Increase container resources:

```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
```

---

## Rollback Procedure

If deployment fails:

```bash
# 1. Stop current version
docker compose down

# 2. Restore database backup
docker compose exec -T db psql -U postgres ems < backup_before_deploy.sql

# 3. Checkout previous version
git checkout <previous-commit-hash>

# 4. Redeploy
docker compose up -d --build

# 5. Verify
curl https://ems.yourcompany.com/api/auth/me
```

---

## Support

For deployment assistance:
- **Documentation**: See SECURITY.md, SSO_SETUP_GUIDE.md
- **Issues**: GitHub Issues
- **Email**: support@yourcompany.com

---

**Last Updated**: October 2025
**Version**: 1.0.0
