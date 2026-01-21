#!/bin/bash
#
# Download Argos Translate models to local models folder
# Usage: ./scripts/download_argos_models.sh [OPTIONS]
# Examples:
#   ./scripts/download_argos_models.sh --all           # Download ALL language pairs
#   ./scripts/download_argos_models.sh --recommended   # Download recommended pairs
#   ./scripts/download_argos_models.sh en vi           # Download en→vi only
#

set -e

# Get script directory and project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
MODELS_DIR="$PROJECT_ROOT/models/argos-translate"

# Set Argos data directory
export ARGOS_TRANSLATE_DATA_DIR="$MODELS_DIR"
export XDG_DATA_HOME="$PROJECT_ROOT/models"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Recommended language pairs (most commonly used)
RECOMMENDED_PAIRS=(
    "en:vi" "vi:en"
    "en:zh" "zh:en"
    "en:ja" "ja:en"
    "en:ko" "ko:en"
    "en:fr" "fr:en"
    "en:de" "de:en"
    "en:es" "es:en"
    "en:it" "it:en"
    "en:pt" "pt:en"
    "en:ru" "ru:en"
)

print_header() {
    echo -e "${BLUE}================================================${NC}"
    echo -e "${BLUE}  Argos Translate Model Downloader${NC}"
    echo -e "${BLUE}================================================${NC}"
    echo ""
}

print_usage() {
    echo "Usage: $0 [OPTIONS] [from_lang to_lang]"
    echo ""
    echo "Options:"
    echo "  --all          Download ALL available language pairs (~100+ pairs)"
    echo "  --recommended  Download recommended pairs (en↔vi,zh,ja,ko,fr,de,es,it,pt,ru)"
    echo "  --list         List available language pairs"
    echo "  --installed    Show installed pairs"
    echo "  --help         Show this help"
    echo ""
    echo "Examples:"
    echo "  $0 en vi           # Download English → Vietnamese"
    echo "  $0 --recommended   # Download recommended pairs"
    echo "  $0 --all           # Download all available pairs"
}

check_python() {
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Error: python3 not found${NC}"
        exit 1
    fi
}

update_index() {
    echo -e "${YELLOW}Updating Argos package index...${NC}"
    python3 -c "
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = '$MODELS_DIR'
os.environ['XDG_DATA_HOME'] = '$PROJECT_ROOT/models'
import argostranslate.package
argostranslate.package.update_package_index()
print('Package index updated.')
"
    echo ""
}

list_available() {
    echo -e "${YELLOW}Available Argos Translate language pairs:${NC}"
    echo ""
    python3 -c "
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = '$MODELS_DIR'
os.environ['XDG_DATA_HOME'] = '$PROJECT_ROOT/models'
import argostranslate.package
argostranslate.package.update_package_index()
available = argostranslate.package.get_available_packages()
pairs = sorted([(p.from_code, p.to_code) for p in available])
print(f'Total: {len(pairs)} language pairs\n')
for from_code, to_code in pairs:
    print(f'  {from_code} → {to_code}')
"
}

list_installed() {
    echo -e "${YELLOW}Installed Argos Translate language pairs:${NC}"
    echo ""
    python3 -c "
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = '$MODELS_DIR'
os.environ['XDG_DATA_HOME'] = '$PROJECT_ROOT/models'
import argostranslate.package
installed = argostranslate.package.get_installed_packages()
if not installed:
    print('  No packages installed.')
else:
    print(f'Total: {len(installed)} language pairs\n')
    for p in sorted(installed, key=lambda x: (x.from_code, x.to_code)):
        print(f'  {p.from_code} → {p.to_code}')
"
}

download_pair() {
    local from_code="$1"
    local to_code="$2"
    
    python3 -c "
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = '$MODELS_DIR'
os.environ['XDG_DATA_HOME'] = '$PROJECT_ROOT/models'
import argostranslate.package

# Check if already installed
installed = argostranslate.package.get_installed_packages()
installed_pairs = {(p.from_code, p.to_code) for p in installed}

if ('$from_code', '$to_code') in installed_pairs:
    print('ALREADY_INSTALLED')
else:
    # Find and install package
    available = argostranslate.package.get_available_packages()
    for pkg in available:
        if pkg.from_code == '$from_code' and pkg.to_code == '$to_code':
            print('DOWNLOADING')
            download_path = pkg.download()
            argostranslate.package.install_from_path(download_path)
            print('SUCCESS')
            exit(0)
    print('NOT_FOUND')
" 2>&1
}

install_pair() {
    local from_code="$1"
    local to_code="$2"
    
    result=$(download_pair "$from_code" "$to_code")
    
    if echo "$result" | grep -q "ALREADY_INSTALLED"; then
        echo -e "  ${GREEN}✓ $from_code → $to_code${NC} (already installed)"
    elif echo "$result" | grep -q "SUCCESS"; then
        echo -e "  ${GREEN}✓ $from_code → $to_code${NC} downloaded"
    elif echo "$result" | grep -q "NOT_FOUND"; then
        echo -e "  ${RED}✗ $from_code → $to_code${NC} not available"
    else
        echo -e "  ${RED}✗ $from_code → $to_code${NC} failed"
    fi
}

download_recommended() {
    echo -e "${YELLOW}Downloading recommended language pairs...${NC}"
    echo ""
    
    for pair in "${RECOMMENDED_PAIRS[@]}"; do
        IFS=':' read -r from_code to_code <<< "$pair"
        install_pair "$from_code" "$to_code"
    done
}

download_all() {
    echo -e "${YELLOW}Downloading ALL available language pairs...${NC}"
    echo -e "${YELLOW}This may take a while and use several GB of disk space.${NC}"
    echo ""
    
    python3 -c "
import os
os.environ['ARGOS_TRANSLATE_DATA_DIR'] = '$MODELS_DIR'
os.environ['XDG_DATA_HOME'] = '$PROJECT_ROOT/models'
import argostranslate.package

# Update index
argostranslate.package.update_package_index()

# Get all available packages
available = argostranslate.package.get_available_packages()
installed = argostranslate.package.get_installed_packages()
installed_pairs = {(p.from_code, p.to_code) for p in installed}

total = len(available)
for i, pkg in enumerate(sorted(available, key=lambda x: (x.from_code, x.to_code)), 1):
    pair = (pkg.from_code, pkg.to_code)
    if pair in installed_pairs:
        print(f'[{i}/{total}] ✓ {pkg.from_code} → {pkg.to_code} (already installed)')
    else:
        print(f'[{i}/{total}] ⬇ {pkg.from_code} → {pkg.to_code}...')
        try:
            download_path = pkg.download()
            argostranslate.package.install_from_path(download_path)
            print(f'[{i}/{total}] ✓ {pkg.from_code} → {pkg.to_code} installed')
        except Exception as e:
            print(f'[{i}/{total}] ✗ {pkg.from_code} → {pkg.to_code} failed: {e}')

print('\nDone!')
"
}

# Main
print_header
check_python

# Create models directory
mkdir -p "$MODELS_DIR"
echo -e "Models directory: ${BLUE}$MODELS_DIR${NC}"
echo ""

# Parse arguments
if [ $# -eq 0 ]; then
    print_usage
    exit 0
fi

case "$1" in
    --help|-h)
        print_usage
        exit 0
        ;;
    --list|-l)
        update_index
        list_available
        exit 0
        ;;
    --installed|-i)
        list_installed
        exit 0
        ;;
    --all|-a)
        download_all
        ;;
    --recommended|-r)
        update_index
        download_recommended
        ;;
    *)
        if [ $# -ge 2 ]; then
            update_index
            install_pair "$1" "$2"
        else
            echo -e "${RED}Error: Please specify both source and target language${NC}"
            echo "Example: $0 en vi"
            exit 1
        fi
        ;;
esac

echo ""
echo -e "${GREEN}Done!${NC}"
echo -e "Models saved to: ${BLUE}$MODELS_DIR${NC}"
