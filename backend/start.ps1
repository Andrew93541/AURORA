# AURORA - Quick Start Backend
# Minimal script to just start the backend server

Write-Host "Starting AURORA Backend..." -ForegroundColor Cyan

# Activate venv
.\venv\Scripts\activate.ps1

# Start server
Write-Host "Backend running on http://localhost:8000" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

python -m app.main
