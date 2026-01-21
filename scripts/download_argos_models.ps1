#
# Download Argos Translate models to local models folder (Windows PowerShell)
# Usage: .\scripts\download_argos_models.ps1 [OPTIONS]
# Examples:
#   .\scripts\download_argos_models.ps1 -Recommended   # Download recommended pairs
#   .\scripts\download_argos_models.ps1 -All           # Download all pairs
#   .\scripts\download_argos_models.ps1 en vi          # Download en→vi only
#

param(
    [switch]$All,
    [switch]$Recommended,
    [switch]$List,
    [switch]$Installed,
    [switch]$Help,
    [string]$From,
    [string]$To
)

$ErrorActionPreference = "Stop"

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
$ModelsDir = Join-Path $ProjectRoot "models\argos-translate"

# Set environment variables
$env:ARGOS_TRANSLATE_DATA_DIR = $ModelsDir
$env:XDG_DATA_HOME = Join-Path $ProjectRoot "models"

# Recommended pairs
$RecommendedPairs = @(
    @("en", "vi"), @("vi", "en"),
    @("en", "zh"), @("zh", "en"),
    @("en", "ja"), @("ja", "en"),
    @("en", "ko"), @("ko", "en"),
    @("en", "fr"), @("fr", "en"),
    @("en", "de"), @("de", "en"),
    @("en", "es"), @("es", "en"),
    @("en", "it"), @("it", "en"),
    @("en", "pt"), @("pt", "en"),
    @("en", "ru"), @("ru", "en")
)

function Show-Header {
    Write-Host "================================================" -ForegroundColor Blue
    Write-Host "  Argos Translate Model Downloader (Windows)" -ForegroundColor Blue
    Write-Host "================================================" -ForegroundColor Blue
    Write-Host ""
}

function Show-Usage {
    Write-Host "Usage: .\download_argos_models.ps1 [OPTIONS] [from_lang to_lang]"
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -All          Download ALL available language pairs"
    Write-Host "  -Recommended  Download recommended pairs"
    Write-Host "  -List         List available pairs"
    Write-Host "  -Installed    Show installed pairs"
    Write-Host "  -Help         Show this help"
    Write-Host ""
    Write-Host "Examples:"
    Write-Host "  .\download_argos_models.ps1 -From en -To vi"
    Write-Host "  .\download_argos_models.ps1 -Recommended"
}

function Update-Index {
    Write-Host "Updating Argos package index..." -ForegroundColor Yellow
    $pythonCode = @"
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = r'$ModelsDir'
os.environ['XDG_DATA_HOME'] = r'$ProjectRoot\models'
import argostranslate.package
argostranslate.package.update_package_index()
print('Done.')
"@
    python -c $pythonCode
    Write-Host ""
}

function Show-Available {
    $pythonCode = @"
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = r'$ModelsDir'
os.environ['XDG_DATA_HOME'] = r'$ProjectRoot\models'
import argostranslate.package
argostranslate.package.update_package_index()
available = argostranslate.package.get_available_packages()
pairs = sorted([(p.from_code, p.to_code) for p in available])
print(f'Total: {len(pairs)} language pairs\n')
for from_code, to_code in pairs:
    print(f'  {from_code} -> {to_code}')
"@
    Write-Host "Available language pairs:" -ForegroundColor Yellow
    python -c $pythonCode
}

function Show-Installed {
    $pythonCode = @"
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = r'$ModelsDir'
os.environ['XDG_DATA_HOME'] = r'$ProjectRoot\models'
import argostranslate.package
installed = argostranslate.package.get_installed_packages()
if not installed:
    print('No packages installed.')
else:
    print(f'Total: {len(installed)} pairs\n')
    for p in sorted(installed, key=lambda x: (x.from_code, x.to_code)):
        print(f'  {p.from_code} -> {p.to_code}')
"@
    Write-Host "Installed language pairs:" -ForegroundColor Yellow
    python -c $pythonCode
}

function Install-Pair {
    param([string]$FromCode, [string]$ToCode)
    
    $pythonCode = @"
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = r'$ModelsDir'
os.environ['XDG_DATA_HOME'] = r'$ProjectRoot\models'
import argostranslate.package

installed = argostranslate.package.get_installed_packages()
installed_pairs = {(p.from_code, p.to_code) for p in installed}

if ('$FromCode', '$ToCode') in installed_pairs:
    print('ALREADY_INSTALLED')
else:
    available = argostranslate.package.get_available_packages()
    for pkg in available:
        if pkg.from_code == '$FromCode' and pkg.to_code == '$ToCode':
            download_path = pkg.download()
            argostranslate.package.install_from_path(download_path)
            print('SUCCESS')
            exit(0)
    print('NOT_FOUND')
"@
    
    $result = python -c $pythonCode 2>&1
    
    if ($result -match "ALREADY_INSTALLED") {
        Write-Host "  ✓ $FromCode → $ToCode (already installed)" -ForegroundColor Green
    } elseif ($result -match "SUCCESS") {
        Write-Host "  ✓ $FromCode → $ToCode downloaded" -ForegroundColor Green
    } elseif ($result -match "NOT_FOUND") {
        Write-Host "  ✗ $FromCode → $ToCode not available" -ForegroundColor Red
    } else {
        Write-Host "  ✗ $FromCode → $ToCode failed" -ForegroundColor Red
    }
}

function Install-Recommended {
    Write-Host "Downloading recommended language pairs..." -ForegroundColor Yellow
    Write-Host ""
    foreach ($pair in $RecommendedPairs) {
        Install-Pair $pair[0] $pair[1]
    }
}

function Install-All {
    Write-Host "Downloading ALL available language pairs..." -ForegroundColor Yellow
    Write-Host "This may take a while..." -ForegroundColor Yellow
    Write-Host ""
    
    $pythonCode = @"
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = r'$ModelsDir'
os.environ['XDG_DATA_HOME'] = r'$ProjectRoot\models'
import argostranslate.package

argostranslate.package.update_package_index()
available = argostranslate.package.get_available_packages()
installed = argostranslate.package.get_installed_packages()
installed_pairs = {(p.from_code, p.to_code) for p in installed}

total = len(available)
for i, pkg in enumerate(sorted(available, key=lambda x: (x.from_code, x.to_code)), 1):
    pair = (pkg.from_code, pkg.to_code)
    if pair in installed_pairs:
        print(f'[{i}/{total}] Already: {pkg.from_code} -> {pkg.to_code}')
    else:
        print(f'[{i}/{total}] Installing: {pkg.from_code} -> {pkg.to_code}')
        try:
            download_path = pkg.download()
            argostranslate.package.install_from_path(download_path)
        except Exception as e:
            print(f'  Failed: {e}')

print('\nDone!')
"@
    python -c $pythonCode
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
    Show-Available
    exit 0
}

if ($Installed) {
    Show-Installed
    exit 0
}

if ($All) {
    Install-All
} elseif ($Recommended) {
    Update-Index
    Install-Recommended
} elseif ($From -and $To) {
    Update-Index
    Install-Pair $From $To
} elseif ($args.Count -ge 2) {
    Update-Index
    Install-Pair $args[0] $args[1]
} else {
    Show-Usage
    exit 0
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
Write-Host "Models saved to: $ModelsDir" -ForegroundColor Blue
