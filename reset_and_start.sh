#!/bin/bash

# Reset and Start Script for RAG System
# This clears old embeddings and restarts with the new lighter model

echo "🔄 Resetting RAG System..."

# Stop any running processes
echo "Stopping any running processes..."
pkill -f "uvicorn main:app" 2>/dev/null
pkill -f "python -m http.server" 2>/dev/null

# Clear old ChromaDB (important after changing embedding model)
echo "Clearing old vector database..."
rm -rf backend/chroma_db
rm -rf backend/uploads/*

echo "✅ Reset complete!"
echo ""
echo "Now starting the system..."
echo ""

# Run the start script
./start.sh
