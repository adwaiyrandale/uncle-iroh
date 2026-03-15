# Uncle Iroh - Philosophical Council AI

## System Design Document

---

# 1. System Overview

The Uncle Iroh Philosophical Council is a multi-agent AI system designed to provide thoughtful life advice grounded in classical philosophy.

Instead of generating a single response, the system simulates a council of philosophers who analyze the user's problem, debate the issue, and produce a final synthesis delivered in the tone of Uncle Iroh.

The system combines:

- curated philosophical texts
- semantic retrieval
- multi-agent reasoning
- structured debate
- mentor-style synthesis

Each philosopher agent is powered by a knowledge base of up to five books.

---

# 2. System Goals

**Primary goals:**

1. Provide grounded philosophical advice
2. Simulate intellectual debate between traditions
3. Produce calm mentor-style responses
4. Maintain explainable reasoning through debate stages

**Non-goals for initial version:**

- Full UI platform
- Large-scale personalization
- Social features
- Complex user profiles

---

# 3. High Level Architecture

```
User Question
        ↓
Theme Classification
        ↓
Philosophy-Specific Retrieval
        ↓
Initial Philosopher Positions
        ↓
Debate Round 1
        ↓
Debate Round 2
        ↓
Moderator Summary
        ↓
Uncle Iroh Mediator
        ↓
Final Response
```

---

# 4. Core Components

1. **User Interface Layer**
2. **Orchestration Layer (LangGraph)**
3. **Retrieval Layer**
4. **Philosopher Agents** (5 agents)
5. **Debate Engine**
6. **Moderator Agent**
7. **Iroh Mediator Agent**
8. **Knowledge Base**

---

# 5. Philosopher Agents

Each agent represents a philosophical tradition with:
- Identity
- Personality profile
- Knowledge base (max 5 books)
- Reasoning prompt
- Debate behavior

## 5.1 Stoic Agent

**Focus:** discipline, emotional control, acceptance of fate

**Books:**
- Meditations - Marcus Aurelius
- Letters from a Stoic - Seneca
- Enchiridion - Epictetus
- Discourses - Epictetus
- A Guide to the Good Life - Irvine

## 5.2 Taoist Agent

**Focus:** natural flow, detachment, wu wei

**Books:**
- Tao Te Ching - Laozi
- Zhuangzi
- Liezi
- The Book of Chuang Tzu

## 5.3 Samurai Agent

**Focus:** discipline, honor, courage

**Books:**
- Hagakure
- The Book of Five Rings - Musashi
- The Unfettered Mind
- Bushido: The Soul of Japan

## 5.4 Existential Agent

**Focus:** meaning, freedom, responsibility

**Books:**
- The Myth of Sisyphus - Camus
- The Stranger - Camus
- Fear and Trembling - Kierkegaard
- Thus Spoke Zarathustra - Nietzsche
- The Gay Science - Nietzsche

## 5.5 Jungian Agent

**Focus:** psychology, archetypes, shadow work

**Books:**
- Man and His Symbols - Jung
- Modern Man in Search of a Soul - Jung
- Memories Dreams Reflections - Jung
- King Warrior Magician Lover - Moore & Gillette

---

# 6. Knowledge Base

Each agent has its own corpus in `knowledge/{philosophy}/`.

```
knowledge/
├── stoic/
│   ├── meditations.txt
│   └── enchiridion.txt
├── taoist/
│   ├── tao_te_ching.txt
│   └── zhuangzi.txt
├── samurai/
│   ├── book_of_five_rings.txt
│   └── hagakure.txt
├── existential/
│   ├── myth_of_sisyphus.txt
│   └── thus_spoke_zarathustra.txt
└── jungian/
    ├── man_and_his_symbols.txt
    └── modern_man.txt
```

---

# 7. Book Ingestion Pipeline

```
Upload Book → Extract Text → Clean → Split Chunks → Embed → Store in Qdrant
```

**Supported formats:** PDF, EPUB, TXT

---

# 8. Chunking Strategy

| Parameter | Value |
|-----------|-------|
| Chunk size | 500-800 tokens |
| Overlap | 100 tokens |

**Metadata:**
```
chunk_id, text, book_title, author, philosophy_type, embedding
```

---

# 9. Vector Database

**Schema:**
```
id, text, book, author, philosophy_type, chunk_index, embedding
```

**Implementation:** Qdrant (per philosophy collections)

---

# 10. Retrieval Process

For each question:

1. Convert to embedding
2. Search per philosophy collection
3. Retrieve top passages

**Default retrieval:**
```
top 3 stoic passages
top 3 taoist passages
top 3 samurai passages
top 3 existential passages
top 3 jungian passages
```

---

# 11. Theme Classification

Questions classified into themes:
- relationships
- discipline
- purpose
- fear
- anger
- failure
- etc.

**Retrieval weighting** based on theme (e.g., "discipline" → samurai heavy, stoic medium)

---

# 12. Philosopher Reasoning Stage

Each philosopher generates an initial position:

**Input:** user question + retrieved passages

**Output:** position statement (~80 tokens)

---

# 13. Debate Engine

**Max rounds:** 3

Each round, agents may:
- Challenge arguments
- Support allies
- Refine positions

**Input:** question, positions, debate_history

**Output:** updated arguments

---

# 14. Alliance Behavior

| Alliance | Philosophers |
|----------|-------------|
| Stoic ↔ Samurai | Discipline-focused |
| Taoist ↔ Jungian | Flow-focused |
| Existential ↔ Jungian | Meaning-focused |

**Typical conflicts:**
- Stoic vs Taoist (control vs flow)
- Samurai vs Taoist (action vs inaction)

---

# 15. Debate History

Stored for all agents to reference:

```
debate_history = [
  { round: 1, stoic: "...", taoist: "..." },
  { round: 2, stoic: "...", taoist: "..." }
]
```

---

# 16. Moderator Agent

**Responsibilities:**
- Identify consensus
- Highlight disagreements
- Extract key insights

**Output:**
```
{
  consensus: "...",
  disagreement: "...",
  key_insight: "..."
}
```

---

# 17. Uncle Iroh Mediator

**Final synthesis:**

- No philosopher names (use metaphors)
- Simple language
- Max 150 words
- Mentor tone

**Example:**
> "When we hold a cup too tightly, the tea spills. The wise path lies in knowing what to hold firmly and what to release..."

---

# 18. System State (LangGraph)

```python
class CouncilState:
    question: str
    theme: str
    passages: dict[str, list]
    positions: dict[str, str]
    debate_history: list
    alliances: dict
    round: int
    moderator_summary: dict
    final_answer: str
```

---

# 19. LangGraph Workflow

```
classifier → retrieval → initial_positions
                                    ↓
                              debate_round
                                    ↓
                        debate_aggregator
                                    ↓
                    ┌───────────────┴───────────────┐
                    ↓                               ↓
              (if rounds < 3)               moderator
                    ↓                               ↓
              debate_round                     iroh_mediator
                                                     ↓
                                               final_response
```

---

# 20. Parallel Execution

Philosopher agents run in parallel for:
- Lower latency
- Independent reasoning

---

# 21. User Modes

| Mode | Description |
|------|-------------|
| **Advice Mode** | Only final synthesis shown |
| **Debate Mode** | Full philosopher perspectives visible |
| **Reflection Mode** | System asks follow-up questions |

---

# 22. API Interface

```python
# POST /api/ask
Request:
{
  "question": "Why do I feel stuck in life?",
  "mode": "advice"  # or "debate" or "reflection"
}

Response:
{
  "answer": "...",
  "philosophical_summary": "...",
  "debate_transcript": [...]  # if mode=debate
}
```

---

# 23. Performance Limits

| Limit | Value |
|-------|-------|
| Philosophers | 5 |
| Books per agent | 5 |
| Debate rounds | 3 |
| Agent response | 80 tokens |
| Mediator response | 150 tokens |

---

# 24. Folder Structure

```
uncle-iroh/
├── agents/
│   ├── __init__.py
│   ├── base.py              # Base agent class
│   ├── stoic_agent.py
│   ├── taoist_agent.py
│   ├── samurai_agent.py
│   ├── existential_agent.py
│   ├── jungian_agent.py
│   ├── moderator.py
│   └── iroh_mediator.py
├── retrieval/
│   ├── __init__.py
│   ├── embedder.py
│   ├── vector_search.py
│   └── classifier.py
├── debate/
│   ├── __init__.py
│   ├── debate_engine.py
│   └── alliance.py
├── knowledge/
│   ├── stoic/
│   ├── taoist/
│   ├── samurai/
│   ├── existential/
│   └── jungian/
├── graph/
│   ├── __init__.py
│   └── council_graph.py
├── api/
│   ├── __init__.py
│   └── server.py
├── services/
│   ├── epub_parser.py
│   ├── chunker.py
│   └── memory.py
├── models/
│   └── schemas.py
├── config.py
├── requirements.txt
└── main.py
```

---

# 25. Backend Services

| Service | Technology |
|---------|------------|
| API | FastAPI |
| Orchestration | LangGraph |
| Vector DB | Qdrant |
| LLM | Claude API |
| Embeddings | Claude Embeddings |
| Chat Memory | Redis |

---

# 26. Safety Controls

**Blocked topics:**
- Self-harm
- Illegal activity
- Medical advice

**Response:** Gentle redirection

---

# 27. Frontend Pages

```
/                       # The Mat (main chat)
/library                # Book library
/add                    # Upload books
/council                # Debate view (see all perspectives)
/reflection             # Reflection mode
```

---

# 28. Future Enhancements

- More philosophers (Confucian, Buddhist, etc.)
- User philosophy preferences weighting
- Long-term memory
- Community shared questions
- Interactive debate visualization

---

# 29. Key Advantages

| Traditional AI | Uncle Iroh Council |
|----------------|-------------------|
| Single perspective | Multi-tradition debate |
| Black box | Visible reasoning |
| Generic advice | Grounded in sources |
| Generic tone | Mentor-style synthesis |

---

# 30. Implementation Priority

## Phase 1 (MVP)
- [ ] Single knowledge base (not per-agent)
- [ ] Basic retrieval
- [ ] Single LLM call
- [ ] Simple response

## Phase 2
- [ ] Per-philosopher retrieval
- [ ] Position generation

## Phase 3
- [ ] Debate engine
- [ ] Moderator
- [ ] Iroh mediator

## Phase 4
- [ ] Theme classification
- [ ] Alliance behavior
- [ ] Multiple rounds
