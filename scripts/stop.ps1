#
# Stop SubtitlesTools frontend and backend servers (Windows PowerShell)
# Usage: .\scripts\stop.ps1
#

Write-Host "Stopping SubtitlesTools servers..." -ForegroundColor Yellow
Write-Host ""

# Stop Backend (port 8000)
$backendProcs = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($backendProcs) {
    Write-Host "Stopping backend (port 8000)..."
    foreach ($pid in $backendProcs) {
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
    Write-Host "✓ Backend stopped" -ForegroundColor Green
} else {
    Write-Host "○ Backend not running" -ForegroundColor Yellow
}

# Stop Frontend (port 5173)
$frontendProcs = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($frontendProcs) {
    Write-Host "Stopping frontend (port 5173)..."
    foreach ($pid in $frontendProcs) {
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
    Write-Host "✓ Frontend stopped" -ForegroundColor Green
} else {
    Write-Host "○ Frontend not running" -ForegroundColor Yellow
}

# Also kill any remaining uvicorn/node processes
Get-Process -Name "python*" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*uvicorn*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Get-Process -Name "node*" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*vite*" } | Stop-Process -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
