#!/bin/bash
#
# Stop SubtitlesTools frontend and backend servers
# Usage: ./scripts/stop.sh [OPTIONS]
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Stopping SubtitlesTools servers...${NC}"
echo ""

# Stop Backend (uvicorn on port 8000)
BACKEND_PIDS=$(lsof -ti :8000 2>/dev/null || true)
if [ -n "$BACKEND_PIDS" ]; then
    echo -e "Stopping backend (port 8000)..."
    echo "$BACKEND_PIDS" | xargs kill -9 2>/dev/null || true
    echo -e "${GREEN}✓ Backend stopped${NC}"
else
    echo -e "${YELLOW}○ Backend not running${NC}"
fi

# Stop Frontend (vite on port 5173)
FRONTEND_PIDS=$(lsof -ti :5173 2>/dev/null || true)
if [ -n "$FRONTEND_PIDS" ]; then
    echo -e "Stopping frontend (port 5173)..."
    echo "$FRONTEND_PIDS" | xargs kill -9 2>/dev/null || true
    echo -e "${GREEN}✓ Frontend stopped${NC}"
else
    echo -e "${YELLOW}○ Frontend not running${NC}"
fi

# Also kill any remaining uvicorn/node processes related to the project
pkill -f "uvicorn app.main:app" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true

echo ""
echo -e "${GREEN}Done!${NC}"
