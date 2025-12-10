# AURORA Testing & Setup Guide

## Current Status
- ✅ Virtual environment created
- 🔄 Installing Phase 1 dependencies (in progress)
- ⏳ Phase 2 dependencies (pending)
- ⏳ MongoDB setup (pending)
- ⏳ Backend testing (pending)
- ⏳ Frontend testing (pending)

## Installation Steps

### 1. Backend Setup
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
pip install watchdog==3.0.0
python -m spacy download en_core_web_sm
```

### 2. Create .env file
```bash
copy .env.example .env
# Edit .env if needed
```

### 3. Start MongoDB
```bash
mongod
# Or use MongoDB Compass/Atlas
```

### 4. Test Backend
```bash
python -m app.main
# Should start on http://localhost:8000
```

### 5. Frontend Setup
```bash
cd ../ui
npm install
npm run dev
# Electron app should launch
```

## Tests to Run

### Backend Tests
1. **Health Check**: `curl http://localhost:8000/system/health`
2. **Create Task**: Submit command via API
3. **Check Agents**: Verify all 5 agents loaded
4. **WebSocket**: Test real-time connection
5. **ML Model**: Train and test intent classifier

### Frontend Tests
1. **Dashboard loads**: Check UI renders
2. **Submit command**: Test task creation
3. **View timeline**: Check agent flow visualization
4. **System metrics**: Verify CPU/memory display
5. **WebSocket**: Check connection indicator

## Common Issues & Fixes

### Issue 1: MongoDB Not Running
**Error**: `Failed to connect to MongoDB`
**Fix**: Start MongoDB service or use MongoDB Atlas

### Issue 2: spaCy Model Missing
**Error**: `Can't find model 'en_core_web_sm'`
**Fix**: `python -m spacy download en_core_web_sm`

### Issue 3: Port Already in Use
**Error**: `Address already in use: 8000`
**Fix**: Change `API_PORT` in `.env` or kill process on port 8000

### Issue 4: Import Errors
**Error**: `ModuleNotFoundError`
**Fix**: Ensure virtual environment is activated and dependencies installed

## Expected Behavior

### Backend Startup
```
Starting AURORA backend...
Connected to MongoDB database: aurora
Database indexes created successfully
Message bus processing started
Loaded 0 learned patterns
System observers started
AURORA backend started successfully
```

### First Command
```
Command: "show system information"
Intent: system_info (rule_based, confidence: 0.8)
Slots: {action: "query", info_type: "all"}
Status: completed
```

## Next Steps After Setup
1. Train ML model: `python -m app.ml.model_trainer`
2. Test with various commands
3. Monitor system events (file changes, app launches)
4. Check MongoDB for logged data
5. Verify WebSocket real-time updates
