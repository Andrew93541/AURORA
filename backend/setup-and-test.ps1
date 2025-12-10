# AURORA - Complete Setup and Test Script
# Run this when you return to complete the setup

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AURORA - Complete Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Activate virtual environment
Write-Host "[1/8] Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\activate.ps1

# Step 2: Install remaining dependencies
Write-Host "[2/8] Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet

# Step 3: Check if MongoDB is running
Write-Host "[3/8] Checking MongoDB..." -ForegroundColor Yellow
$mongoRunning = Get-Process mongod -ErrorAction SilentlyContinue
if (!$mongoRunning) {
    Write-Host "MongoDB is not running. Please start MongoDB first:" -ForegroundColor Red
    Write-Host "  Option 1: Run 'mongod' in a separate terminal" -ForegroundColor Yellow
    Write-Host "  Option 2: Start MongoDB service from Services" -ForegroundColor Yellow
    Write-Host "  Option 3: Use MongoDB Compass to start" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter after starting MongoDB"
}

# Step 4: Test MongoDB connection
Write-Host "[4/8] Testing MongoDB connection..." -ForegroundColor Yellow
python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017'); client.admin.command('ping'); print('MongoDB connected!')"

# Step 5: Create necessary directories
Write-Host "[5/8] Creating directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "app\ml\models" | Out-Null
New-Item -ItemType Directory -Force -Path "app\ml\data" | Out-Null

# Step 6: Test backend startup
Write-Host "[6/8] Testing backend startup..." -ForegroundColor Yellow
Write-Host "Starting backend server (will run for 10 seconds)..." -ForegroundColor Cyan
$job = Start-Job -ScriptBlock {
    Set-Location "d:\Major Project\AURORA\backend"
    .\venv\Scripts\activate.ps1
    python -m app.main
}

Start-Sleep -Seconds 10
Stop-Job $job
Receive-Job $job
Remove-Job $job

# Step 7: Test API endpoints
Write-Host "[7/8] Testing API endpoints..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/system/health" -Method Get
    Write-Host "✓ Health check passed" -ForegroundColor Green
} catch {
    Write-Host "✗ Health check failed - Backend may not be running" -ForegroundColor Red
}

# Step 8: Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Start backend: python -m app.main" -ForegroundColor White
Write-Host "2. Open browser: http://localhost:8000" -ForegroundColor White
Write-Host "3. Test with command: 'show system information'" -ForegroundColor White
Write-Host ""
Write-Host "To start frontend:" -ForegroundColor Yellow
Write-Host "  cd ..\ui" -ForegroundColor White
Write-Host "  npm install" -ForegroundColor White
Write-Host "  npm run dev" -ForegroundColor White
Write-Host ""
