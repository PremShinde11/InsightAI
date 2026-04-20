#!/bin/bash
# start_jupyter.sh - Start Jupyter Lab with intel_ml environment (Linux/Mac version)

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PORT=${1:-8888}
HOST=${2:-0.0.0.0}

echo -e "${GREEN}Activating Intel ML Environment...${NC}"
source C:\\Users\\premy\\pyOne\\intel_ml\\Scripts\\activate

echo -e "${BLUE}Starting Jupyter Lab...${NC}"
echo -e "${YELLOW}Access at: http://$HOST:$PORT${NC}"
echo ""

jupyter lab --ip=$HOST --port=$PORT --no-browser --allow-root
