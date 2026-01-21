#!/bin/bash
#
# Download all Faster-Whisper models to local models folder
# Usage: ./scripts/download_whisper_models.sh [model_size]
# Examples:
#   ./scripts/download_whisper_models.sh          # Download all models
#   ./scripts/download_whisper_models.sh small    # Download only 'small' model
#

set -e

# Get script directory and project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
MODELS_DIR="$PROJECT_ROOT/models/whisper"

# Available Whisper models (from smallest to largest)
ALL_MODELS=(
    "tiny"
    "tiny.en"
    "base"
    "base.en"
    "small"
    "small.en"
    "medium"
    "medium.en"
    "large-v1"
    "large-v2"
    "large-v3"
)

# Recommended models for most users
RECOMMENDED_MODELS=(
    "tiny"
    "base"
    "small"
    "medium"
    "large-v3"
)

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}================================================${NC}"
    echo -e "${BLUE}  Faster-Whisper Model Downloader${NC}"
    echo -e "${BLUE}================================================${NC}"
    echo ""
}

print_usage() {
    echo "Usage: $0 [OPTIONS] [model_size]"
    echo ""
    echo "Options:"
    echo "  --all          Download ALL models (including .en variants)"
    echo "  --recommended  Download recommended models (tiny, base, small, medium, large-v3)"
    echo "  --list         List available models"
    echo "  --help         Show this help"
    echo ""
    echo "Model sizes: tiny, base, small, medium, large-v1, large-v2, large-v3"
    echo "English-only:  tiny.en, base.en, small.en, medium.en"
    echo ""
    echo "Examples:"
    echo "  $0 small           # Download 'small' model only"
    echo "  $0 --recommended   # Download recommended models"
    echo "  $0 --all           # Download all models"
}

list_models() {
    echo -e "${YELLOW}Available Faster-Whisper models:${NC}"
    echo ""
    echo "Multi-language models:"
    echo "  tiny      (~75 MB)   - Fastest, lowest quality"
    echo "  base      (~145 MB)  - Fast, basic quality"
    echo "  small     (~488 MB)  - Good balance of speed/quality"
    echo "  medium    (~1.5 GB)  - Better quality, slower"
    echo "  large-v1  (~3.1 GB)  - High quality"
    echo "  large-v2  (~3.1 GB)  - Improved large model"
    echo "  large-v3  (~3.1 GB)  - Best quality (recommended)"
    echo ""
    echo "English-only models (faster for English):"
    echo "  tiny.en, base.en, small.en, medium.en"
    echo ""
}

download_model() {
    local model_name="$1"
    local model_path="$MODELS_DIR/models--Systran--faster-whisper-$model_name"
    
    if [ -d "$model_path" ]; then
        echo -e "${GREEN}✓ $model_name${NC} (already downloaded)"
        return 0
    fi
    
    echo -e "${YELLOW}⬇ Downloading $model_name...${NC}"
    
    # Use Python with faster-whisper to download
    python3 -c "
import os
os.environ['HF_HOME'] = '$MODELS_DIR'
from faster_whisper import WhisperModel
print('  Loading model (this will download if not cached)...')
model = WhisperModel('$model_name', device='cpu', compute_type='int8', download_root='$MODELS_DIR')
print('  Done!')
" 2>&1 | grep -v "^$"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ $model_name downloaded successfully${NC}"
    else
        echo -e "${RED}✗ Failed to download $model_name${NC}"
        return 1
    fi
}

# Main
print_header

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
        list_models
        exit 0
        ;;
    --all|-a)
        echo -e "${YELLOW}Downloading ALL Whisper models...${NC}"
        echo ""
        for model in "${ALL_MODELS[@]}"; do
            download_model "$model"
        done
        ;;
    --recommended|-r)
        echo -e "${YELLOW}Downloading recommended Whisper models...${NC}"
        echo ""
        for model in "${RECOMMENDED_MODELS[@]}"; do
            download_model "$model"
        done
        ;;
    *)
        # Check if valid model name
        valid=false
        for model in "${ALL_MODELS[@]}"; do
            if [ "$1" == "$model" ]; then
                valid=true
                break
            fi
        done
        
        if [ "$valid" = true ]; then
            download_model "$1"
        else
            echo -e "${RED}Error: Unknown model '$1'${NC}"
            echo ""
            list_models
            exit 1
        fi
        ;;
esac

echo ""
echo -e "${GREEN}Done!${NC}"
echo -e "Models saved to: ${BLUE}$MODELS_DIR${NC}"
