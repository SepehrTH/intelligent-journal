# 🧠 Intelligent Journal

An AI-powered personal journaling system that lets you have natural conversations with your past. Built with FastAPI, RAG, and semantic search.

## ✨ Features

- **Conversational Interface**: Ask questions about your journal in natural language
- **Semantic Search**: Find relevant entries based on meaning, not just keywords
- **Context-Aware Responses**: AI maintains conversation history and references your actual entries
- **Fast & Async**: Built with async SQLAlchemy for efficient database operations
- **Modular Architecture**: Clean separation between API, business logic, and data layers

## 🎯 What Problem Does This Solve?

Traditional journals are write-only - hard to search through and review. This system makes your journal **searchable and conversational**. Instead of scrolling through months of entries, just ask:

- "What did I do last Tuesday?"
- "When was the last time I felt anxious?"
- "What activities make me happiest?"

## 🏗️ Tech Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy (async ORM)
- SQLite (database)

**AI/ML:**
- Sentence Transformers (embeddings)
- Groq API (LLM inference)
- RAG (Retrieval Augmented Generation)

## 🚀 How It Works

1. **Write Entry** → System generates semantic embedding (384-dim vector)
2. **Ask Question** → System converts question to embedding
3. **Search** → Finds most similar entries using cosine similarity
4. **Generate Response** → LLM reads relevant entries and answers naturally

## 🛠️ Installation
```bash
# Clone repository
git clone https://github.com/yourusername/intelligent-journal.git
cd intelligent-journal

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Add your GROQ_API_KEY to .env

# Run the application
python main.py
```

**Ask a question:**
```json
POST /api/v1/chat
{
  "message": "What did I work on recently?",
  "conversation_id": "optional-id-for-continuing-conversation"
}
```

**Response:**
```json
{
  "response": "You recently worked on your journal app and learned about RAG systems. You were feeling productive!",
  "conversation_id": "abc-123"
}
```


**Built with ❤️ as part of learning full-stack AI development**
