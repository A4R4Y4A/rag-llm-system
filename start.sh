#!/bin/bash

# RAG Local LLM System - Startup Script
# This script checks dependencies and starts the application

set -e

echo "🚀 Starting RAG Local LLM System..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Ollama is installed
echo "📋 Checking dependencies..."
if ! command -v ollama &> /dev/null; then
    echo -e "${RED}❌ Ollama is not installed${NC}"
    echo ""
    echo "Please install Ollama:"
    echo "  macOS: brew install ollama"
    echo "  Or download from: https://ollama.ai"
    echo ""
    exit 1
fi
echo -e "${GREEN}✅ Ollama is installed${NC}"

# Check if Ollama is running
echo "🔍 Checking if Ollama is running..."
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo -e "${YELLOW}⚠️  Ollama is not running. Starting Ollama...${NC}"
    ollama serve &
    OLLAMA_PID=$!
    sleep 3
    echo -e "${GREEN}✅ Ollama started${NC}"
else
    echo -e "${GREEN}✅ Ollama is already running${NC}"
fi

# Check if the model is available
echo "🔍 Checking for LLM model..."
MODEL="llama3.1"
if ! ollama list | grep -q "$MODEL"; then
    echo -e "${YELLOW}⚠️  Model '$MODEL' not found. Downloading...${NC}"
    echo "This may take a few minutes..."
    ollama pull $MODEL
    echo -e "${GREEN}✅ Model downloaded${NC}"
else
    echo -e "${GREEN}✅ Model '$MODEL' is available${NC}"
fi

# Check Python
echo "🔍 Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python 3 is installed${NC}"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
cd backend
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Start backend
echo ""
echo "🔧 Starting backend server..."
python main.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 3

# Start frontend
echo "🎨 Starting frontend..."
cd frontend
if command -v python3 &> /dev/null; then
    python3 -m http.server 8080 &
    FRONTEND_PID=$!
fi
cd ..

echo ""
echo -e "${GREEN}✅ Application started successfully!${NC}"
echo ""
echo "📍 Access the application at:"
echo "   Frontend: http://localhost:8080"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all servers"
echo ""

# Trap Ctrl+C to cleanup
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    if [ ! -z "$OLLAMA_PID" ]; then
        kill $OLLAMA_PID 2>/dev/null || true
    fi
    echo "✅ Servers stopped"
    exit 0
}

trap cleanup INT

# Wait for user to stop
wait
