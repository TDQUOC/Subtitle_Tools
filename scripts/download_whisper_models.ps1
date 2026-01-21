#
# Download Faster-Whisper models to local models folder (Windows PowerShell)
# Usage: .\scripts\download_whisper_models.ps1 [model_size]
# Examples:
#   .\scripts\download_whisper_models.ps1 -Recommended   # Download recommended models
#   .\scripts\download_whisper_models.ps1 -All           # Download all models
#   .\scripts\download_whisper_models.ps1 small          # Download 'small' model only
#

param(
    [switch]$All,
    [switch]$Recommended,
    [switch]$List,
    [switch]$Help,
    [string]$Model
)

$ErrorActionPreference = "Stop"

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
$ModelsDir = Join-Path $ProjectRoot "models\whisper"

# Models
$AllModels = @("tiny", "tiny.en", "base", "base.en", "small", "small.en", "medium", "medium.en", "large-v1", "large-v2", "large-v3")
$RecommendedModels = @("tiny", "base", "small", "medium", "large-v3")

function Show-Header {
    Write-Host "================================================" -ForegroundColor Blue
    Write-Host "  Faster-Whisper Model Downloader (Windows)" -ForegroundColor Blue
    Write-Host "================================================" -ForegroundColor Blue
    Write-Host ""
}

function Show-Usage {
    Write-Host "Usage: .\download_whisper_models.ps1 [OPTIONS] [model_size]"
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -All          Download ALL models"
    Write-Host "  -Recommended  Download recommended models (tiny, base, small, medium, large-v3)"
    Write-Host "  -List         List available models"
    Write-Host "  -Help         Show this help"
    Write-Host ""
    Write-Host "Examples:"
    Write-Host "  .\download_whisper_models.ps1 small"
    Write-Host "  .\download_whisper_models.ps1 -Recommended"
}

function Show-Models {
    Write-Host "Available Faster-Whisper models:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Multi-language: tiny, base, small, medium, large-v1, large-v2, large-v3"
    Write-Host "English-only:   tiny.en, base.en, small.en, medium.en"
    Write-Host ""
}

function Download-Model {
    param([string]$ModelName)
    
    Write-Host "Downloading $ModelName..." -ForegroundColor Yellow
    
    $pythonCode = @"
import os
os.environ['HF_HOME'] = r'$ModelsDir'
from faster_whisper import WhisperModel
print('  Loading model...')
model = WhisperModel('$ModelName', device='cpu', compute_type='int8', download_root=r'$ModelsDir')
print('  Done!')
"@
    
    python -c $pythonCode
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ $ModelName downloaded successfully" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to download $ModelName" -ForegroundColor Red
    }
}

# Main
Show-Header

# Create directory
if (!(Test-Path $ModelsDir)) {
    New-Item -ItemType Directory -Path $ModelsDir -Force | Out-Null
}
Write-Host "Models directory: $ModelsDir" -ForegroundColor Blue
Write-Host ""

if ($Help) {
    Show-Usage
    exit 0
}

if ($List) {
    Show-Models
    exit 0
}

if ($All) {
    Write-Host "Downloading ALL Whisper models..." -ForegroundColor Yellow
    foreach ($m in $AllModels) {
        Download-Model $m
    }
} elseif ($Recommended) {
    Write-Host "Downloading recommended Whisper models..." -ForegroundColor Yellow
    foreach ($m in $RecommendedModels) {
        Download-Model $m
    }
} elseif ($Model) {
    if ($AllModels -contains $Model) {
        Download-Model $Model
    } else {
        Write-Host "Error: Unknown model '$Model'" -ForegroundColor Red
        Show-Models
        exit 1
    }
} elseif ($args.Count -gt 0) {
    $Model = $args[0]
    if ($AllModels -contains $Model) {
        Download-Model $Model
    } else {
        Write-Host "Error: Unknown model '$Model'" -ForegroundColor Red
        Show-Models
        exit 1
    }
} else {
    Show-Usage
    exit 0
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
