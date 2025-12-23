# RAG Local LLM System

A **100% local and private** Retrieval-Augmented Generation (RAG) system that allows you to upload documents and ask questions based on their content. All processing happens on your machine - no API keys required, no data leaves your computer.

![Privacy Badge](https://img.shields.io/badge/Privacy-100%25%20Local-green)
![No API Keys](https://img.shields.io/badge/API%20Keys-Not%20Required-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🌟 Features

- **🔒 100% Private & Local**: All processing happens on your machine
- **🚫 No API Keys Required**: Uses Ollama for local LLM inference
- **📄 Multi-Format Support**: PDF, TXT, MD, CSV, JSON files
- **🧠 Intelligent Chunking**: Smart document splitting for optimal retrieval
- **⚡ Fast Vector Search**: Local semantic search using sentence-transformers
- **💡 Context-Aware Answers**: LLM generates answers based on retrieved context
- **📚 Source Citations**: Shows which document chunks were used
- **🎨 Premium UI**: Modern, responsive interface with smooth animations

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (HTML/CSS/JS)               │
│  • Chat Interface  • File Upload  • Settings  • Real-time  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                        │
│  • Document Processing  • Vector Store  • RAG Engine       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────┬──────────────────┬──────────────────────┐
│  Ollama LLM      │  ChromaDB        │  Sentence-Transformers│
│  (Llama/Mistral) │  (Vector Store)  │  (Embeddings)        │
└──────────────────┴──────────────────┴──────────────────────┘
```

## 📋 Prerequisites

- **Python 3.8+**
- **Ollama** - [Install from ollama.ai](https://ollama.ai)
- **8GB+ RAM** recommended (16GB for larger models)

## 🚀 Quick Start

### 1. Install Ollama

**macOS:**
```bash
brew install ollama
```

**Or download from:** [https://ollama.ai](https://ollama.ai)

### 2. Clone and Setup

```bash
cd /Users/aarnavarya/Internship\ _Project/rag-llm-system
```

### 3. Run the Application

```bash
bash start.sh
```

The script will:
- ✅ Check if Ollama is installed and running
- ✅ Download the LLM model (Llama 3.1) if needed
- ✅ Install Python dependencies
- ✅ Start the backend server
- ✅ Start the frontend server

### 4. Access the Application

Open your browser and navigate to:
- **Frontend**: [http://localhost:8080](http://localhost:8080)
- **Backend API**: [http://localhost:8000](http://localhost:8000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

## 📖 Usage

### Upload Documents

1. **File Upload**: Click or drag files into the upload area
   - Supported formats: PDF, TXT, MD, CSV, JSON
   - Maximum file size: 50MB

2. **Text Upload**: Click "Paste Text" to directly input text content

### Ask Questions

1. Type your question in the input field
2. Press Enter or click the send button
3. The system will:
   - Retrieve relevant context from your documents
   - Generate an answer using the local LLM
   - Show source citations

### Settings

- **Model**: Choose between Llama 3.1, Mistral, or Phi-3
- **Results**: Adjust the number of context chunks to retrieve (1-10)

### Clear Documents

Click "Clear All Documents" to remove all uploaded documents from the vector store.

## 🛠️ Manual Setup

If you prefer to set up manually:

### Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start server
python main.py
```

### Frontend

```bash
cd frontend

# Start simple HTTP server
python3 -m http.server 8080
```

### Ollama

```bash
# Start Ollama service
ollama serve

# Pull a model (in another terminal)
ollama pull llama3.1
```

## 📁 Project Structure

```
rag-llm-system/
├── backend/
│   ├── main.py                 # FastAPI server
│   ├── config.py               # Configuration settings
│   ├── embeddings.py           # Local embedding generation
│   ├── vector_store.py         # ChromaDB integration
│   ├── document_processor.py   # Document loading & chunking
│   ├── rag_engine.py          # RAG logic & LLM integration
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── index.html             # Main HTML
│   ├── styles.css             # Premium styling
│   └── app.js                 # Frontend logic
├── start.sh                   # Startup script
└── README.md                  # This file
```

## 🔧 Configuration

Edit `backend/config.py` to customize:

- **Ollama Model**: Change `OLLAMA_MODEL` (llama3.1, mistral, phi3)
- **Chunk Size**: Adjust `CHUNK_SIZE` for document splitting
- **Top K Results**: Modify `TOP_K_RESULTS` for retrieval
- **Embedding Model**: Change `EMBEDDING_MODEL` for different embeddings

## 🎯 API Endpoints

### Upload File
```bash
POST /upload/file
Content-Type: multipart/form-data

curl -X POST -F "file=@document.pdf" http://localhost:8000/upload/file
```

### Upload Text
```bash
POST /upload/text
Content-Type: application/json

curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "Your text here", "source_name": "my_document"}' \
  http://localhost:8000/upload/text
```

### Ask Question
```bash
POST /ask
Content-Type: application/json

curl -X POST -H "Content-Type: application/json" \
  -d '{"question": "What is this about?"}' \
  http://localhost:8000/ask
```

### Clear Documents
```bash
DELETE /documents

curl -X DELETE http://localhost:8000/documents
```

### Health Check
```bash
GET /health

curl http://localhost:8000/health
```

## 🔒 Privacy & Security

- ✅ **No external API calls** - Everything runs locally
- ✅ **No data collection** - Your documents stay on your machine
- ✅ **No internet required** - After initial setup
- ✅ **No API keys** - Completely self-contained

## 🐛 Troubleshooting

### Ollama not found
```bash
# Install Ollama
brew install ollama

# Or download from https://ollama.ai
```

### Model not available
```bash
# Pull the model manually
ollama pull llama3.1
```

### Port already in use
```bash
# Change ports in config.py (backend) or start.sh (frontend)
```

### Out of memory
```bash
# Use a smaller model
ollama pull phi3
# Then update config.py: OLLAMA_MODEL = "phi3"
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📄 License

MIT License - feel free to use this project for any purpose.

## 🙏 Acknowledgments

- **Ollama** - Local LLM inference
- **ChromaDB** - Vector database
- **Sentence-Transformers** - Embedding generation
- **FastAPI** - Backend framework
- **LangChain** - Document processing utilities

---

**Made with ❤️ for privacy-conscious AI enthusiasts**
