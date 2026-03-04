# Deployment Guide

> Complete guide for deploying Workflow Manager to staging and production.

---

## Prerequisites

- Linux/Unix server (Ubuntu 20.04+ recommended)
- Docker & Docker Compose installed
- Git installed
- SSH access to server
- Domain name with DNS configured
- (Optional) GitHub SSH key configured

---

## Server Setup

### 1. Provision Server

```bash
# SSH into your server
ssh ubuntu@your-server-ip

# Update system packages
sudo apt-get update && sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install Git
sudo apt-get install -y git

# Verify installations
docker --version
docker-compose --version
git --version
```

### 2. Create Application Directory

```bash
# Create deployment directory
sudo mkdir -p /opt/workflow-{staging,production}
sudo chown $USER:$USER /opt/workflow-{staging,production}

# Initialize git repos
cd /opt/workflow-staging
git init --bare
cd /opt/workflow-production
git init --bare
```

### 3. Create Post-Receive Hooks

**For Staging (`/opt/workflow-staging/hooks/post-receive`):**

```bash
#!/bin/bash

# Deployment logic goes here
# This is triggered when code is pushed
```

Make executable:
```bash
chmod +x /opt/workflow-staging/hooks/post-receive
chmod +x /opt/workflow-production/hooks/post-receive
```

---

## Staging Deployment (Auto)

### Trigger Mechanism

Staging deploys automatically when you push to `develop` branch:

```bash
git push origin develop
```

This triggers GitHub Actions CI/CD pipeline:
1. ✅ Run tests & linting
2. 🐳 Build Docker images
3. 📤 Push to container registry
4. 🚀 Deploy to staging server

### Manual Deployment

If you need to deploy manually:

```bash
# SSH to staging server
ssh ubuntu@staging-ip

# Navigate to app directory
cd /opt/workflow-staging

# Pull latest code
git pull origin develop

# Set environment variables
export IMAGE_TAG=$(git rev-parse --short HEAD)
export DOCKER_REGISTRY=ghcr.io/your-org

# Pull images and restart
docker compose -f docker-compose.staging.yml pull
docker compose -f docker-compose.staging.yml up -d

# Run migrations
docker compose -f docker-compose.staging.yml exec backend alembic upgrade head

# Check health
curl -s http://localhost:3001/api/health | jq
```

---

## Production Deployment (Manual Approval)

### Prerequisites

GitHub Secrets configured (see below).

### Deployment Process

1. **Create Release PR**
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b release/v1.0.0
   # Update version numbers in files
   git push origin release/v1.0.0
   ```

2. **Merge to Main**
   ```bash
   # Create PR: release/v1.0.0 → main
   # Get approvals from maintainers
   # GitHub Actions automatically runs
   ```

3. **Approve Deployment**
   - GitHub will pause and ask for approval in the `production` environment
   - One authorized reviewer must approve the deployment
   - Deployment proceeds automatically after approval

4. **Verification**
   - Health checks run automatically
   - If health check fails, automatic rollback triggers
   - Check logs: `make dev-logs`

### Manual Production Deployment

If GitHub Actions fails:

```bash
ssh ubuntu@prod-ip
cd /opt/workflow-production

# Set variables
export IMAGE_TAG=v1.0.0
export DOCKER_REGISTRY=ghcr.io/your-org

# Backup database first!
./scripts/backup-db.sh

# Deploy
docker compose -f docker-compose.production.yml pull
docker compose -f docker-compose.production.yml up -d

# Migrate (zero-downtime with multiple backend instances)
docker compose -f docker-compose.production.yml run --rm backend alembic upgrade head

# Verify
curl -s https://yourdomain.com/api/health | jq
```

---

## GitHub Secrets Configuration

Set these in GitHub Settings > Secrets & Variables > Actions:

### Staging Secrets
```
STAGING_HOST=staging.example.com
STAGING_USER=ubuntu
STAGING_SSH_KEY=... (begins with -----BEGIN RSA PRIVATE KEY-----)
STAGING_API_URL=https://api.staging.yourdomain.com
STAGING_WS_URL=wss://api.staging.yourdomain.com
```

### Production Secrets
```
PROD_HOST=prod.example.com
PROD_USER=ubuntu
PROD_SSH_KEY=... (begins with -----BEGIN RSA PRIVATE KEY-----)
PROD_API_URL=https://api.yourdomain.com
PROD_WS_URL=wss://api.yourdomain.com
```

### Shared Secrets
```
JWT_SECRET=... (32 hex chars: openssl rand -hex 32)
JWT_REFRESH_SECRET=... (32 hex chars)
POSTGRES_PASSWORD=... (strong password)
REDIS_PASSWORD=... (strong password)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/... (optional)
CODECOV_TOKEN=... (optional)
```

### How to Create SSH Key

```bash
# On your local machine
ssh-keygen -t rsa -b 4096 -f workflow-deploy -C "deployment key"

# This creates:
# - workflow-deploy (PRIVATE KEY - paste as PROD_SSH_KEY)
# - workflow-deploy.pub (PUBLIC KEY - add to server's ~/.ssh/authorized_keys)

# Add public key to server
ssh-copy-id -i workflow-deploy.pub ubuntu@prod-ip

# In GitHub: paste private key content into Actions secret
```

---

## SSL/HTTPS Setup

### Using Let's Encrypt with Certbot

```bash
sudo apt-get install certbot python3-certbot-nginx -y

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Copy certificates to app directory
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ./nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ./nginx/ssl/key.pem
sudo chown $USER:$USER ./nginx/ssl/*

# Auto-renewal (runs daily)
sudo certbot renew --dry-run
```

### Manual SSL Certificate

If using a provider like AWS ACM, copy certificates:
```bash
cp /path/to/cert.pem ./nginx/ssl/cert.pem
cp /path/to/key.pem ./nginx/ssl/key.pem
```

---

## Monitoring & Logging

### View Logs

```bash
# Backend logs
docker compose logs -f backend

# Full stack logs
docker compose logs -f

# Nginx access logs
docker compose exec nginx tail -f /var/log/nginx/access.log

# PostgreSQL logs
docker compose logs -f postgres
```

### Health Checks

```bash
# API health
curl https://yourdomain.com/api/health

# Backend health
curl http://localhost:3001/api/health

# Database connectivity
docker compose exec postgres pg_isready
```

### Disk Usage Monitoring

```bash
# Check Docker disk usage
docker system df

# Cleanup unused images/containers (safe)
docker system prune -f

# View PostgreSQL data size
docker compose exec postgres du -sh /var/lib/postgresql/data
```

---

## Backup & Disaster Recovery

### Database Backups

```bash
#!/bin/bash
# backup-db.sh

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"

mkdir -p $BACKUP_DIR

# Full database dump
docker compose exec postgres pg_dump -U admin workflow_db | \
  gzip > $BACKUP_DIR/workflow_db_${TIMESTAMP}.sql.gz

# Keep only last 10 backups
ls -t $BACKUP_DIR/workflow_db_*.sql.gz | tail -n +11 | xargs rm -f

echo "✅ Backup created: workflow_db_${TIMESTAMP}.sql.gz"
```

### Point-in-Time Recovery

```bash
# List available backups
ls -lah /backups/

# Restore from backup
gunzip -c /backups/workflow_db_20240304_100000.sql.gz | \
  docker compose exec -T postgres psql -U admin workflow_db
```

### Automated Backups

Add to cron:
```bash
# Run backup daily at 2 AM
0 2 * * * /opt/workflow-production/scripts/backup-db.sh >> /var/log/workflow-backups.log 2>&1
```

---

## Rollback Procedure

### If Deployment Fails

```bash
# Check what went wrong
curl https://yourdomain.com/api/health

# View recent logs
docker compose logs backend --tail=50

# Rollback to previous version
docker compose -f docker-compose.production.yml down
git reset --hard HEAD~1
docker compose -f docker-compose.production.yml pull
docker compose -f docker-compose.production.yml up -d

# Restore database from backup if needed
# (see Backup & Disaster Recovery section)
```

---

## Performance Tuning

### Database Connection Pooling
Edit `app/config.py`:
```python
# Tune for your server size
pool_size=20          # Connections to keep open
max_overflow=10       # Additional temporary connections
pool_pre_ping=True    # Check connection health
```

### Redis Cache
```bash
# Monitor Redis performance
docker compose exec redis redis-cli info stats

# Monitor memory usage
docker compose exec redis redis-cli info memory
```

### Nginx Caching
Update `nginx/nginx.conf`:
```nginx
# Cache static assets for 1 year
location ~* \.(js|css|png|jpg|jpeg|gif|ico)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

---

## Scaling (Advanced)

### Horizontal Scaling - Multiple Backend Instances

```yaml
# docker-compose.production.yml
backend:
  deploy:
    replicas: 3  # Run 3 instances
  
services:
  backend:
    image: ...
```

Then:
```bash
docker compose -f docker-compose.production.yml up -d --scale backend=3
```

Nginx will automatically load-balance across instances.

### Database Replication (Staging)

```bash
# Create read replica
docker run -d \
  -e PGUSER=admin \
  -e POSTGRES_PASSWORD=secret \
  --name postgres-replica \
  -p 5433:5432 \
  postgres:15-alpine
```

---

## Troubleshooting

### Out of Memory
```bash
# Check memory usage
docker stats

# Increase Docker memory limit in /etc/docker/daemon.json
{
  "memory": "2g",
  "memory-swap": "2g"
}
```

### Network Issues
```bash
# Test connectivity
docker compose exec backend curl http://postgres:5432

# Check DNS resolution
docker compose exec backend nslookup postgres

# Restart networking
docker network prune -f
docker compose up -d
```

### Database Locks
```bash
# Check active connections
docker compose exec postgres psql -U admin -c "SELECT count(*) FROM pg_stat_activity;"

# Terminate idle connections if needed
docker compose exec postgres psql -U admin -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename = 'admin' AND state = 'idle';"
```

---

## Checklist for Production Release

- [ ] All tests passing (coverage ≥ 80%)
- [ ] Code reviewed and approved
- [ ] Database migrations tested
- [ ] Backup created and verified
- [ ] SSL certificate valid
- [ ] Environment variables configured
- [ ] Slack notifications enabled
- [ ] Monitoring/alerting set up
- [ ] Rollback plan reviewed
- [ ] Team notified of deployment window

---

*For additional support, open an issue or contact the team.*
