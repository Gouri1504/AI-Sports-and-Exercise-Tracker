#!/bin/bash
# Start FastAPI backend services

echo "🚀 Starting AI Sports Tracker API Services..."
echo "============================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Redis is running
echo -e "\n${YELLOW}Checking Redis...${NC}"
if ! redis-cli ping > /dev/null 2>&1; then
    echo "❌ Redis is not running. Starting Redis..."
    if command -v brew &> /dev/null; then
        brew services start redis
    elif command -v systemctl &> /dev/null; then
        sudo systemctl start redis
    else
        echo "Please start Redis manually: redis-server"
        exit 1
    fi
    sleep 2
fi
echo -e "${GREEN}✅ Redis is running${NC}"

# Create necessary directories
mkdir -p data/uploads
mkdir -p logs

# Start Celery worker in background (using thread pool for TensorFlow compatibility)
echo -e "\n${YELLOW}Starting Celery worker (thread pool mode)...${NC}"
celery -A src.api.tasks.celery_app worker --pool=threads --concurrency=4 --loglevel=info --logfile=logs/celery.log &
CELERY_PID=$!
echo -e "${GREEN}✅ Celery worker started (PID: $CELERY_PID)${NC}"
echo "   🧵 Using thread pool (TensorFlow-safe)"

# Start Celery Flower (monitoring) in background
echo -e "\n${YELLOW}Starting Celery Flower (monitoring)...${NC}"
celery -A src.api.tasks.celery_app flower --port=5555 &
FLOWER_PID=$!
echo -e "${GREEN}✅ Celery Flower started (PID: $FLOWER_PID)${NC}"
echo "   📊 Monitor at: http://localhost:5555"

# Wait a moment for services to start
sleep 3

# Start FastAPI server
echo -e "\n${YELLOW}Starting FastAPI server...${NC}"
echo -e "${GREEN}✅ API will be available at:${NC}"
echo "   📖 Docs: http://localhost:8000/api/docs"
echo "   🔍 ReDoc: http://localhost:8000/api/redoc"
echo "   💚 Health: http://localhost:8000/health"
echo ""
echo "Press Ctrl+C to stop all services"
echo "============================================="

# Trap Ctrl+C and kill background processes
trap "echo '\n\n👋 Stopping services...'; kill $CELERY_PID $FLOWER_PID; exit" INT

# Start FastAPI (this will run in foreground)
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

