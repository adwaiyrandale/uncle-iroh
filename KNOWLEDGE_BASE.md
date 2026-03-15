# Uncle Iroh - Technical Knowledge Base

A comprehensive guide to understanding the Uncle Iroh RAG system for interviews and resume discussions.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Technology Stack](#3-technology-stack)
4. [RAG Pipeline Deep Dive](#4-rag-pipeline-deep-dive)
5. [Vector Database Design](#5-vector-database-design)
6. [API Endpoints](#6-api-endpoints)
7. [Frontend Architecture](#7-frontend-architecture)
8. [Design Patterns](#8-design-patterns)
9. [Interview Talking Points](#9-interview-talking-points)
10. [Trade-offs & Decisions](#10-trade-offs--decisions)

---

## 1. Project Overview

### What is Uncle Iroh?

Uncle Iroh is a **personal RAG (Retrieval-Augmented Generation) assistant** that synthesizes advice from your library of philosophical and strategic texts. Think of it as having a wise mentor who has read all your books and can draw connections between them.

### Core Features

- **EPUB Ingestion**: Parse and extract text from EPUB files
- **Semantic Search**: Find relevant passages using vector embeddings
- **LLM Synthesis**: Generate advice grounded in source material
- **Chat Memory**: Maintain conversation context across sessions
- **Source Citations**: Show which passages informed the response

### Use Cases

- Decision-making with wisdom from multiple traditions
- Study companion that connects ideas across books
- Personal philosophy advisor
- Active reading tool (chunking forces engagement)

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js)                      │
│                                                                  │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐                 │
│   │ Library  │    │   Add    │    │   The    │                 │
│   │  Page    │    │   Book   │    │   Mat    │                 │
│   └──────────┘    └──────────┘    └──────────┘                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/REST
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                          │
│                                                                  │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│   │   Upload     │  │    Query     │  │    Chat      │        │
│   │    API       │  │     API      │  │     API      │        │
│   └──────┬───────┘  └──────┬───────┘  └──────┬───────┘        │
│          │                  │                  │                  │
│          ▼                  ▼                  ▼                  │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │                      RAG Pipeline                         │  │
│   │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │  │
│   │  │  EPUB   │→ │ Chunker │→ │Embedder │→ │  Qdrant │    │  │
│   │  │ Parser  │  │         │  │         │  │  Store  │    │  │
│   │  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │  │
│   │                         ↓                               │  │
│   │                   ┌─────────┐                           │  │
│   │                   │ Claude  │ ← Synthesis               │  │
│   │                   └─────────┘                           │  │
│   └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
         ┌───────────────────┼───────────────────┐
         ▼                   ▼                   ▼
   ┌───────────┐      ┌───────────┐      ┌───────────┐
   │  Qdrant   │      │  Claude   │      │  Redis    │
   │  (6333)   │      │   API     │      │  (6379)   │
   └───────────┘      └───────────┘      └───────────┘
```

### Data Flow: Ask a Question

```
User: "How should I prepare for a hard conversation?"

1. Query API receives question
2. Generate embedding via Claude
3. Search Qdrant (top-K passages)
4. Build prompt with sources
5. Call Claude for synthesis
6. Return answer + citations
7. Store in Redis for context
```

---

## 3. Technology Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.11** | Primary language |
| **FastAPI** | REST API framework |
| **Anthropic SDK** | Claude API client |
| **Qdrant** | Vector database for embeddings |
| **Redis** | Chat history / session storage |
| **BeautifulSoup** | EPUB HTML parsing |
| **lxml** | XML/HTML processing |

### Frontend
| Technology | Purpose |
|------------|---------|
| **Next.js 14** | React framework with App Router |
| **React 18** | UI library |
| **Tailwind CSS** | Styling |
| **shadcn/ui** | Component library |
| **TypeScript** | Type safety |

### Infrastructure
| Technology | Purpose |
|------------|---------|
| **Docker** | Containerization |
| **Qdrant** | Vector similarity search |
| **Redis** | In-memory data store |

---

## 4. RAG Pipeline Deep Dive

### 4.1 EPUB Parsing

```
EPUB File (ZIP)
    │
    ▼
┌─────────────────┐
│  Parse content  │  ← Read content.opf for metadata
│     .opf        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Extract Chapters│  ← Find .html/.xhtml files
│   from ZIP      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  BeautifulSoup  │  ← Strip tags, extract text
│  Clean HTML    │
└────────┬────────┘
         │
         ▼
    List[Chapter]
    (title, text)
```

**Key Challenge**: EPUBs have varied structures - some use XHTML, some HTML, some have messy formatting.

**Solution**: We handle both `.html` and `.xhtml`, strip script/style/nav tags, and skip very short chapters (<100 chars).

### 4.2 Text Chunking

**Configuration**:
- Chunk size: 500 characters
- Overlap: 50 characters

**Algorithm**:
```
1. Clean text (normalize whitespace)
2. Split at sentence boundaries (don't cut mid-sentence)
3. Accumulate sentences until CHUNK_SIZE
4. Add overlap from previous chunk
5. Repeat
```

**Why sentence-aware splitting?**
- Better semantic coherence than fixed-size
- Passages make more sense when retrieved

### 4.3 Embedding Generation

**Model**: Claude Embeddings (`claude-embedding-3-5-20241022`)

**Vector Dimensions**: 1024

**Process**:
```
Passages (text) → Batch API → Embeddings → Qdrant
```

**Batch Processing**: Send up to 100 passages per API call for efficiency.

### 4.4 Retrieval

**Method**: Cosine similarity search

**Process**:
```
User Query → Generate Embedding → Qdrant K-NN Search → Top-K Passages
```

**Default K**: 5 passages

### 4.5 Synthesis (Generation)

**Model**: Claude Sonnet 4

**Prompt Structure**:
```
SYSTEM: You are a wise advisor, like Uncle Iroh...

USER:
Context from books:
---
Source 1: Musashi
Chapter: The Way
Relevance: 0.92
Passage: "The way of the warrior..."
---

Question: How should I prepare for a difficult conversation?
```

---

## 5. Vector Database Design

### Collection Schema

```python
{
    "id": "uuid",
    "vector": [float],  # 1024 dimensions
    "payload": {
        "book_id": "string",
        "book_title": "string",
        "author": "string",
        "chapter": "string",
        "text": "string",     # The passage
        "chunk_index": int
    }
}
```

### Query Payload

When searching, we return:
- `book_title` - for citation
- `author` - for citation  
- `chapter` - for citation
- `text` - the actual passage
- `score` - cosine similarity (relevance)

### Why Qdrant?

1. **Fast** - Written in Rust, memory-mapped vectors
2. **Pythonic** - Good client library
3. **Filtering** - Can filter by metadata (book_id, etc.)
4. **Standalone** - Runs as container, not requiring Elasticsearch

---

## 6. API Endpoints

### Books API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/books` | Upload EPUB |
| GET | `/api/books` | List all books |
| GET | `/api/books/{id}` | Get book details |
| DELETE | `/api/books/{id}` | Delete book |

### Query API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/query` | Ask question |

Request:
```json
{
  "question": "How should I handle conflict?",
  "conversation_id": "optional-uuid"
}
```

Response:
```json
{
  "answer": "Like Iroh would say...",
  "sources": [
    {
      "book_title": "Musashi",
      "author": "Eiji Yoshikawa",
      "chapter": "The Way of Strategy",
      "passage": "The way of the warrior...",
      "relevance_score": 0.89
    }
  ],
  "conversation_id": "uuid"
}
```

### Chat API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Create conversation |
| GET | `/api/chat/history/{id}` | Get messages |
| DELETE | `/api/chat/history/{id}` | Clear history |

---

## 7. Frontend Architecture

### Pages

1. **The Mat** (`/`) - Main chat interface
2. **Library** (`/library`) - Book grid
3. **Add Book** (`/add`) - EPUB upload

### Design System: "The Dojo"

**Theme**: Dark, meditative, focused

**Color Palette**:
| Role | Hex |
|------|-----|
| Background | #0a0a0b |
| Surface | #18181b |
| Primary (Bronze) | #d4a574 |
| Text | #e4e4e7 |

### Component Library

Using shadcn/ui:
- Button (glassmorphism variant)
- Card
- Input

Custom components:
- BookCard
- ChatMessage
- SourceCard
- UploadZone

---

## 8. Design Patterns

### 8.1 RAG Pattern

The core innovation - retrieve relevant context, then generate.

```
Query → Embed → Search → Context → LLM → Response
```

### 8.2 Chunking Strategy

**Fixed-size with overlap** - Simple but effective.

**Trade-offs**:
- ✅ Fast, predictable
- ✅ Good for short passages
- ❌ May split paragraphs
- ❌ No semantic awareness

### 8.3 Conversation Memory

Redis-backed with sliding window (last 10 messages).

**Structure**:
```json
{
  "conversation:uuid": {
    "id": "uuid",
    "created_at": "timestamp",
    "messages": [
      {"role": "user", "content": "..."},
      {"role": "assistant", "content": "..."}
    ]
  }
}
```

### 8.4 Metadata Storage

Books stored in JSON file (`data/books/books.json`).

**Trade-off**: Simpler than database for personal use, but doesn't scale.

---

## 9. Interview Talking Points

### "Tell me about the project"

> "Uncle Iroh is a personal RAG assistant I built - think of it as having a wise mentor who has read all your books and can draw connections between them.
>
> It's a full-stack app: Next.js frontend with a dark 'Dojo' aesthetic, Python FastAPI backend, Qdrant vector database for semantic search, and Claude for LLM synthesis.
>
> The core challenge was building the RAG pipeline - parsing EPUBs, chunking text intelligently, generating embeddings, and retrieving relevant passages to ground the LLM's responses."

### "What is RAG and why use it?"

> "RAG (Retrieval-Augmented Generation) combines retrieval and generation. Instead of relying solely on the LLM's training data, we retrieve relevant context from our own documents and feed it to the LLM.
>
> This gives us:
> 1. **Ground truth** - Answers come from specific sources
> 2. **Attribution** - Can cite where info came from
> 3. **Updatability** - Add new books without retraining
> 4. **Reduced hallucination** - LLM sticks to retrieved context"

### "How does semantic search work?"

> "We convert text into vectors (embeddings) using Claude. Vectors capture semantic meaning - texts with similar meaning have similar vectors, even if they don't share words.
>
> We store these vectors in Qdrant, a vector database. When a user asks a question, we:
> 1. Convert the question to a vector
> 2. Search for nearest vectors (cosine similarity)
> 3. Return the top-K most relevant passages"

### "What challenges did you face?"

> "Several:
> 1. **EPUB parsing** - EPUBs have varied structures, had to handle both HTML and XHTML, messy formatting
> 2. **Chunking** - Had to decide on chunk size (500 chars) and overlap (50) - too small loses context, too large loses precision
> 3. **Citation accuracy** - Can't verify LLM actually used the cited sources (known LLM limitation)
> 4. **Context window** - Claude has limits on how much context we can include"

### "Why not use local models?"

> "I chose Claude API because:
> 1. **Quality** - Best reasoning/synthesis available
> 2. **Simplicity** - No local GPU needed
> 3. **Embeddings** - Claude embeddings are excellent
>
> For production, could add Ollama as fallback - same API interface, just swap the client."

---

## 10. Trade-offs & Decisions

| Decision | Rationale | Trade-off |
|----------|-----------|-----------|
| Claude API | Best reasoning, good embeddings | Costs money, requires internet |
| Qdrant | Fast, standalone, Python client | Less mature than Elasticsearch |
| JSON for books | Simple for personal use | Doesn't scale, no queries |
| 500 char chunks | Balance of context vs precision | May split paragraphs |
| Top-K = 5 | Enough context, not overwhelming | May miss relevant passages |
| Redis memory | Fast, session support | Adds infrastructure |

### What I'd Do Differently

1. **PostgreSQL + pgvector** - Single database instead of Qdrant + JSON
2. **LangChain** - Would simplify RAG orchestration
3. **Streaming responses** - Better UX for long answers
4. **Evaluation framework** - Measure retrieval quality

---

## Quick Reference

| Term | Meaning |
|------|---------|
| RAG | Retrieval-Augmented Generation |
| Embedding | Vector representation of text |
| Vector DB | Database optimized for similarity search |
| Chunk | Text passage for embedding |
| K-NN | K-Nearest Neighbors search |
| Cosine similarity | Measure of vector similarity |

---

## Running the Project

```bash
# Infrastructure
docker run -d -p 6333:6333 qdrant/qdrant
docker run -d -p 6379:6379 redis

# Backend
cd backend
cp .env.example .env  # Add ANTHROPIC_API_KEY
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

---

## Resources

- [RAG Overview](https://arxiv.org/abs/2005.11401)
- [Qdrant Docs](https://qdrant.tech/documentation/)
- [Claude API](https://docs.anthropic.com/)
- [EPUB Format](https://www.w3.org/publishing/epub3/)
