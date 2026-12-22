# Uncle Iroh - Philosophical Council AI

A multi-agent AI system that simulates a council of philosophers debating life's questions, synthesizing wisdom through Uncle Iroh's mentor voice.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![Next.js](https://img.shields.io/badge/next.js-14-black)
![Status](https://img.shields.io/badge/status-active-green)

## Features

- **Multi-Agent Council**: 5 philosopher agents debate your questions
- **Philosophical Traditions**: Stoicism, Taoism, Bushido, Existentialism, Jungian Psychology
- **Structured Debate**: Multiple rounds of discussion with alliance behaviors
- **Moderator Analysis**: Identifies consensus and disagreements
- **Iroh Synthesis**: Final advice in Uncle Iroh's wise, mentor voice
- **Two Modes**: Advice (final answer) or Debate (see full discussion)
- **Book Library**: EPUB upload is exposed in the UI and API, but ingestion is blocked in the default setup (see [Library](#library))

## Architecture

```
User Question
        ↓
Theme Classification (relationships, discipline, purpose, etc.)
        ↓
Placeholder Passages by Philosophy
        ↓
Initial Positions from 5 Philosophers
        ↓
Debate Rounds (3 max)
        ↓
Moderator Summary
        ↓
Uncle Iroh Synthesis
        ↓
Final Response
```

## Philosophers

| Philosopher | Focus | Traditions |
|-------------|-------|------------|
| 🪨 Stoic | Discipline, emotional control | Marcus Aurelius, Seneca |
| 🌊 Taoist | Natural flow, wu wei | Laozi, Zhuangzi |
| ⚔️ Samurai | Honor, courage, action | Musashi, Hagakure |
| 🔥 Existential | Meaning, freedom | Nietzsche, Camus |
| 🔮 Jungian | Archetypes, shadow | Jung |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (for Qdrant and Redis)
- Anthropic API Key (Claude)

### Installation

```bash
git clone https://github.com/adwaiyrandale/uncle-iroh.git
cd uncle-iroh

# Backend
cd backend
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY
python -m pip install -r requirements.txt 'httpx<0.28'

# Frontend
cd ../frontend
npm install
```

The `httpx<0.28` constraint lets the pinned Anthropic 0.18.0 client initialize:
it passes a `proxies` argument that HTTPX 0.28 removed. This does not fix
[EPUB ingestion](#library).

### Running Services

```bash
# Start Qdrant (vector database)
docker run -d -p 6333:6333 qdrant/qdrant

# Start Redis (chat history)
docker run -d -p 6379:6379 redis
```

### Running the Application

```bash
# Terminal 1: Backend
cd backend
uvicorn main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

Open http://localhost:3000

## Usage

### The Mat (Home) - Advice Mode

Ask a question and receive Uncle Iroh's synthesized wisdom. Simple and direct.

### Council Page - Debate Mode

Watch the full debate:
1. See initial positions from each philosopher
2. Expand debate rounds to see back-and-forth
3. Read moderator's summary of consensus and disagreements
4. Get final wisdom from Uncle Iroh

### Library

EPUB upload cannot complete with the pinned dependencies. The
[embedder](backend/services/embedder.py) calls `client.embeddings.create`,
which the [Anthropic Python client pinned to 0.18.0](https://github.com/anthropics/anthropic-sdk-python/blob/v0.18.0/src/anthropic/_client.py)
does not expose. The council currently uses placeholder passages rather than
retrieving from uploaded books.

## API Endpoints

### Council (Main Feature)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/council` | Ask the council |
| GET | `/api/council/modes` | Get available modes |

### Books

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/books` | Upload EPUB (ingestion blocked; see [Library](#library)) |
| GET | `/api/books` | List books |
| DELETE | `/api/books/{id}` | Delete book |

### Example

```bash
# Ask the council
curl -X POST http://localhost:8000/api/council \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I find purpose?", "mode": "debate"}'
```

## Project Structure

```
uncle-iroh/
├── backend/
│   ├── main.py              # Backend entry point
│   ├── agents/              # Philosophers, moderator, and Iroh
│   ├── api/                 # Council, books, query, and chat routes
│   ├── graph/               # Council orchestration
│   ├── retrieval/           # Theme classification
│   └── services/            # Book ingestion, embeddings, and memory
├── agents/, graph/, retrieval/ # Top-level counterparts not used by the backend quick start
├── frontend/
│   ├── app/
│   │   ├── page.tsx       # The Mat (advice)
│   │   ├── council/       # Debate view
│   │   ├── library/       # Book library
│   │   └── add/          # Upload books
│   └── components/
└── DESIGN.md              # Full design doc
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Next.js 14, React, Tailwind |
| Backend | Python FastAPI |
| Agents | Claude Sonnet 4 |
| Vector DB | Qdrant |
| Chat | Redis |
| Orchestration | Custom (LangGraph-style) |

## Configuration

Edit `backend/.env`:

```bash
ANTHROPIC_API_KEY=your_key_here
QDRANT_HOST=localhost
QDRANT_PORT=6333
REDIS_URL=redis://localhost:6379
```

## Future Enhancements

- [ ] Reflection mode (follow-up questions)
- [ ] More philosophers (Buddhist, Confucian)
- [ ] User philosophy preferences
- [ ] Interactive debate visualization
- [ ] User Archetype Profile - Input personal info, get Jungian archetype analysis
- [ ] Personalized advice based on user's archetype and tendencies

---

Built with inspiration from the wisdom of many traditions.
