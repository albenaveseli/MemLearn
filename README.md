#  MemLearn — AI Learning Assistant with Persistent Memory

> A personal AI learning assistant that truly **remembers you** — your name, your subjects, your progress, and your conversations — across sessions and weeks.

---

##  Overview

Most AI assistants suffer from a fundamental limitation: **amnesia**. Every conversation starts from zero. MemLearn solves this by combining a local Large Language Model with a persistent memory system and Retrieval-Augmented Generation (RAG), creating a personalized tutor that grows with you over time.

**Built entirely with free, local, privacy-first tools — no API keys, no internet required, no cost.**

---

##  Key Features

###  Persistent Memory (Cross-Session)
- Remembers your **name, subject, learning style, and level** permanently
- Stores the **full conversation history** with timestamps in a local SQLite database
- On every restart, greets you by name and recalls previous discussions
- *"What did we talk about last time?"* — and it actually knows

###  RAG over Your Study Materials
- Upload **your own PDF notes, textbooks, or slides**
- The system indexes them using semantic embeddings (ChromaDB)
- When you ask a question, it searches your materials and answers with citations
- Responses marked with **📄 From your notes** badge when using your documents

###  Local AI — Free and Private
- Powered by **Mistral** via **Ollama** — runs 100% on your machine
- No data sent to any server
- No subscription, no API key, no cost

###  Beautiful Chat Interface
- Clean, modern UI built with **Streamlit**
- Sidebar with profile management and document upload
- Real-time chat with conversation history
- Adjustable learning style, level, and subject

---

##  Architecture

```
┌─────────────────────────────────────────────┐
│           Streamlit UI (app.py)             │
│     Chat Interface + Profile Sidebar        │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│         Agent Controller (agent.py)         │
│   Orchestrates memory, RAG, and LLM calls   │
└────────┬─────────────────────┬──────────────┘
         │                     │
┌────────▼────────┐   ┌────────▼────────────┐
│  Memory Manager │   │    RAG Engine       │
│   (memory.py)   │   │     (rag.py)        │
│                 │   │                     │
│  SQLite DB      │   │  ChromaDB           │
│  ─ profile      │   │  sentence-          │
│  ─ history      │   │  transformers       │
└─────────────────┘   └────────┬────────────┘
                               │
                    ┌──────────▼────────────┐
                    │   Ollama + Mistral    │
                    │   (Local LLM)        │
                    └───────────────────────┘
```

---

##  Project Structure

```
MemLearn/
│
├── app.py              # Streamlit UI — main application
├── agent.py            # Agent controller — orchestrates everything
├── memory.py           # Persistent memory manager (SQLite)
├── rag.py              # RAG engine (ChromaDB + embeddings)
├── create_test_pdf.py  # Script to generate test study material
│
├── docs/               # Place your PDF study materials here
│   └── ml_notes.pdf    # Example study material (auto-generated)
│
├── memlearn.db         # SQLite database (auto-created, gitignored)
├── chroma_db/          # Vector database (auto-created, gitignored)
├── venv/               # Python virtual environment (gitignored)
│
└── README.md
```

---

##  Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| LLM | Mistral via Ollama | Intelligent response generation |
| Persistent Memory | SQLite (Python built-in) | Store profile and chat history |
| Vector Database | ChromaDB | Semantic search over documents |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | Convert text to vectors |
| UI Framework | Streamlit | Chat interface and file upload |
| PDF Processing | pypdf | Extract text from PDF files |
| Language | Python 3.12+ | Core application logic |

---

##  Installation & Setup

### Prerequisites
- Python 3.10 or higher
- [Ollama](https://ollama.com/download) installed on your system
- ~5GB disk space (for the Mistral model)

### Step 1 — Clone the repository
```bash
git clone https://github.com/yourusername/MemLearn.git
cd MemLearn
```

### Step 2 — Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install ollama chromadb sentence-transformers streamlit fpdf2 pypdf
```

### Step 4 — Pull the AI model
```bash
ollama pull mistral
```
> This downloads ~4GB. Only needed once.

### Step 5 — Run the application
```bash
streamlit run app.py
```

The app opens automatically in your browser at `http://localhost:8501`

---

##  Usage

### First Launch
1. Enter your name when prompted
2. Set your subject (e.g., "Machine Learning", "Computer Science")
3. Choose your learning level and style in the sidebar
4. Start asking questions!

### Upload Study Materials
1. In the sidebar, click **"Upload PDF"**
2. Select any PDF — your notes, textbook chapters, slides
3. The system indexes it automatically
4. Ask questions about your material — responses will cite it directly

### Example Interactions

```
You: What is machine learning?
MemLearn [📄 From your notes]: Hello Albena! According to your notes,
Machine Learning is a branch of artificial intelligence that enables
computers to learn from data without being explicitly programmed...

---

You: (After restarting the app)
What did we talk about last time?

MemLearn: Last time, Albena, we discussed Machine Learning and I
provided an example of how supervised learning works with image
classification...
```

---

##  Core Modules Explained

### `memory.py` — The Memory Layer
Handles all database operations using Python's built-in `sqlite3` library.

**Database schema:**
```sql
-- Stores user profile as key-value pairs
CREATE TABLE profile (
    key   TEXT PRIMARY KEY,
    value TEXT
);

-- Stores full conversation history
CREATE TABLE history (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    role      TEXT,       -- 'user' or 'assistant'
    message   TEXT,
    timestamp TEXT
);
```

**Key functions:**
- `init_db()` — Creates database and tables on first run
- `save_profile(key, value)` — Stores user preferences permanently
- `get_profile(key)` — Retrieves stored preferences
- `save_message(role, message)` — Logs every message to history
- `get_history(limit)` — Retrieves recent conversation for LLM context

---

### `rag.py` — The Knowledge Layer
Implements Retrieval-Augmented Generation using ChromaDB and sentence-transformers.

**How it works:**
1. PDF text is extracted and split into overlapping chunks (~300 words each)
2. Each chunk is converted to a vector embedding using `all-MiniLM-L6-v2`
3. Embeddings are stored in ChromaDB (persistent vector database)
4. On each query, the question is embedded and semantically searched
5. Top matching chunks are injected into the LLM prompt as context

---

### `agent.py` — The Brain
Orchestrates all components: builds dynamic system prompts from the user profile, retrieves relevant context from RAG, manages conversation history, and calls the Mistral model via Ollama.

**Dynamic system prompt example:**
```
You are MemLearn, a friendly personal learning assistant.
Student: Albena | Style: practical examples | Level: intermediate
Subject: Computer Science
Rules:
1. ALWAYS respond in English only
2. Always call student by name
3. When you receive CONTEXT, use it and say 'According to your notes...'
```

---

##  Key Concepts Implemented

| Concept | Implementation |
|---------|---------------|
| Stateful AI Agent | SQLite persistent memory across sessions |
| RAG (Retrieval-Augmented Generation) | ChromaDB + semantic search |
| Prompt Engineering | Dynamic system prompt with user profile |
| Context Window Management | Last 6 messages injected into each request |
| Local LLM Deployment | Ollama + Mistral, fully offline |
| Semantic Search | Sentence embeddings + cosine similarity |
| Modular Architecture | Separation of concerns across 4 modules |

---

##  Privacy

All data stays on your machine:
-  No data sent to external servers
-  No API keys required
-  LLM runs locally via Ollama
-  Database stored locally (`memlearn.db`)
-  Vector store stored locally (`chroma_db/`)

---

##  Limitations

- Mistral (local) is less capable than GPT-4 for complex reasoning
- Albanian language responses may be inconsistent — English recommended
- RAG quality depends on the structure and clarity of uploaded PDFs
- First response after starting may be slow while Mistral loads into RAM

---

##  Roadmap

- [ ] Multi-user support with separate profiles
- [ ] Quiz generation from uploaded materials
- [ ] Progress tracking dashboard with visualizations
- [ ] Support for more file types (DOCX, PPTX, TXT)
- [ ] Hybrid RAG (dense + sparse BM25 retrieval)
- [ ] Integration with university course platforms

---

##  License

MIT License — free to use, modify, and distribute.

---

##  Author

Built as a learning project exploring **Stateful AI Agents**, **RAG systems**, and **local LLM deployment**.

> *"The difference between a regular chatbot and MemLearn is the same as the difference between a stranger and an old friend — the stranger makes you start over every time, the friend never forgets."*
