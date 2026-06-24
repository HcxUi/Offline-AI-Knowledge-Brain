# Offline AI Knowledge Brain 🧠

A private, secure, and completely offline RAG (Retrieval-Augmented Generation) system.

## Features
- **File Upload**: Semantic processing of PDF documents.
- **Local Embeddings**: Uses `sentence-transformers` for local vectorization.
- **Vector Search**: Uses `ChromaDB` for high-performance semantic retrieval.
- **Local LLM**: Powered by `Ollama` (Mistral/Llama3).
- **Premium UI**: Clean, dark-mode Flutter interface.

## Quick Start

### 1. Prerequisites
- [Ollama](https://ollama.com) installed and running.
- Pull the model: `ollama pull mistral`

### 2. Backend Setup
1. Create a virtual environment: `python -m venv venv`
2. Activate it: `.\venv\Scripts\Activate.ps1`
3. Install dependencies: `pip install -r requirements.txt`
4. Run the API: `python -m backend.main`

### 3. Flutter App Setup
1. Go to `flutter_app` folder.
2. Get dependencies: `flutter pub get`
3. Run the app: `flutter run -d windows`

## Architecture
- **Backend**: FastAPI
- **AI Logic**: LangChain, SentenceTransformers, ChromaDB
- **Frontend**: Flutter
- **LLM Engine**: Ollama
