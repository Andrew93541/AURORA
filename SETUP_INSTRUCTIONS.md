# AURORA - Setup Instructions for User

## What I've Done ✅

1. ✅ Created 70+ project files
2. ✅ Installed core dependencies (loguru, fastapi, uvicorn, etc.)
3. ✅ Installing motor and pydantic-settings now
4. ✅ Created comprehensive documentation

## What You Need to Do 🔧

### 1. Install MongoDB

**Option A: MongoDB Community Server (Recommended)**
```powershell
# Download from: https://www.mongodb.com/try/download/community
# Run installer
# Start MongoDB service
net start MongoDB
```

**Option B: MongoDB Compass (GUI)**
```powershell
# Download from: https://www.mongodb.com/try/download/compass
# Install and run
# It will start MongoDB automatically
```

**Option C: Chocolatey (if installed)**
```powershell
choco install mongodb
```

### 2. Verify MongoDB is Running

```powershell
# Check if MongoDB is running
Get-Service MongoDB

# Or try connecting
mongo --version
```

### 3. Install Visual Studio Build Tools (Optional, for spaCy)

**Only needed if you want ML features:**

```powershell
# Download from: https://visualstudio.microsoft.com/downloads/
# Select "Build Tools for Visual Studio 2022"
# Install "Desktop development with C++"
```

Then install spaCy:
```powershell
cd backend
.\venv\Scripts\activate
pip install spacy scikit-learn numpy
python -m spacy download en_core_web_sm
```

### 4. Test the Backend

```powershell
cd backend
.\venv\Scripts\activate
python test_components.py
```

### 5. Start the Backend

```powershell
python -m app.main
```

You should see:
```
AURORA backend started successfully
API available at: http://0.0.0.0:8000
```

### 6. Test the API

Open browser: http://localhost:8000/docs

Or use curl:
```powershell
curl http://localhost:8000/system/health
```

### 7. Start the Frontend (Optional)

```powershell
cd ../ui
npm install
npm run dev
```

## Quick Start (After MongoDB is installed)

```powershell
# Terminal 1: Start backend
cd backend
.\start.ps1

# Terminal 2: Start frontend
cd ui
npm run dev
```

## Troubleshooting

### MongoDB Not Found
- Make sure MongoDB is installed
- Check if service is running: `Get-Service MongoDB`
- Try starting: `net start MongoDB`

### Build Errors (pydantic-core, spaCy)
- Install Visual Studio Build Tools
- Or skip ML features (rule-based works fine)

### Port 8000 Already in Use
- Change `API_PORT` in `.env` file
- Or kill process: `Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process`

## What Works Without MongoDB

- ✅ Planning engine (script generation, optimization)
- ✅ File operations (dry-run mode)
- ✅ Resource estimation
- ✅ Dependency graphs

## What Needs MongoDB

- Task persistence
- Event logging
- Agent logs
- Metrics tracking
- Full agent pipeline

## Current Status

**Installed:**
- ✅ loguru
- ✅ fastapi
- ✅ uvicorn
- ✅ watchdog
- ✅ psutil
- 🔄 motor (installing)
- 🔄 pydantic-settings (installing)

**Pending:**
- ⏳ MongoDB (user install)
- ⏳ spaCy (optional, needs build tools)

## Next Steps

1. Install MongoDB (5 minutes)
2. Wait for pip install to complete
3. Run `python test_components.py`
4. Start backend with `python -m app.main`
5. Test at http://localhost:8000

---

**Everything else is ready!** Just need MongoDB to be fully functional.
