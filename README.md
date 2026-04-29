#  MemLearn — AI Learning Assistant with Persistent Memory

A personal AI learning assistant that remembers you across sessions.

## Features
-  Persistent memory across sessions (SQLite)
-  RAG over your study materials (ChromaDB)
-  Local LLM via Ollama (Mistral) — free, no API key
-  Beautiful chat UI (Streamlit)

## Tech Stack
- Python, Ollama, Mistral, ChromaDB, SQLite, Streamlit

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install ollama chromadb sentence-transformers streamlit fpdf2
ollama pull mistral
python app.py
```

## Run
```bash
streamlit run app.py
```