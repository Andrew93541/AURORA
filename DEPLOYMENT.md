# AURORA - Deployment Guide

## Production Deployment

### Prerequisites
- Python 3.9+
- MongoDB 4.4+
- Node.js 18+
- 2GB RAM minimum
- 10GB disk space

### Backend Deployment

#### 1. Environment Setup
```bash
# Create production .env
cp .env.example .env

# Edit .env for production
# Change SECRET_KEY to a strong random value
# Set SANDBOX_DRY_RUN=false (if ready for real operations)
# Set API_RELOAD=false
# Set LOG_LEVEL=WARNING
```

#### 2. Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

#### 3. MongoDB Setup
```bash
# Option A: Local MongoDB
mongod --dbpath /path/to/data

# Option B: MongoDB Atlas (Cloud)
# Update MONGODB_URL in .env with Atlas connection string
```

#### 4. Run Backend
```bash
# Development
python -m app.main

# Production with Gunicorn (Linux)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Production with Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend Deployment

#### 1. Build Frontend
```bash
cd ui
npm install
npm run build
```

#### 2. Package Electron App
```bash
npm run electron:build
```

This creates installers in `ui/dist/`.

### Docker Deployment (Recommended)

#### 1. Create Dockerfile (Backend)
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY .env .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. Create docker-compose.yml
```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:4.4
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - mongodb
    environment:
      - MONGODB_URL=mongodb://mongodb:27017

volumes:
  mongodb_data:
```

#### 3. Run with Docker
```bash
docker-compose up -d
```

### Security Checklist

- [ ] Change SECRET_KEY in .env
- [ ] Enable HTTPS (use nginx reverse proxy)
- [ ] Set up firewall rules
- [ ] Enable MongoDB authentication
- [ ] Restrict CORS origins
- [ ] Add rate limiting
- [ ] Enable request logging
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure backups

### Monitoring

#### Health Checks
```bash
# Backend health
curl http://localhost:8000/system/health

# MongoDB health
mongo --eval "db.adminCommand('ping')"
```

#### Logs
```bash
# Backend logs
tail -f logs/aurora.log

# MongoDB logs
tail -f /var/log/mongodb/mongod.log
```

### Backup Strategy

#### MongoDB Backup
```bash
# Backup
mongodump --out /backup/$(date +%Y%m%d)

# Restore
mongorestore /backup/20240101
```

#### Application Backup
```bash
# Backup learned patterns and models
tar -czf aurora-backup.tar.gz app/ml/models app/ml/data
```

### Performance Tuning

#### Backend
- Use multiple workers (4-8 for production)
- Enable caching for frequent queries
- Use connection pooling for MongoDB
- Optimize agent execution times

#### MongoDB
- Create indexes on frequently queried fields
- Enable compression
- Use replica sets for high availability

### Troubleshooting

#### Backend won't start
1. Check MongoDB is running
2. Verify .env configuration
3. Check port 8000 is available
4. Review logs for errors

#### High memory usage
1. Reduce number of workers
2. Limit concurrent tasks
3. Clear old logs and data

#### Slow responses
1. Check MongoDB indexes
2. Optimize agent logic
3. Enable caching
4. Use async operations

### Scaling

#### Horizontal Scaling
- Run multiple backend instances
- Use load balancer (nginx)
- Share MongoDB instance
- Use Redis for message bus

#### Vertical Scaling
- Increase RAM for ML models
- Add more CPU cores
- Use SSD for MongoDB

---

**Production Ready**: Follow this guide for deploying AURORA in production environments.
