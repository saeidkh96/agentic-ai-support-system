
# 🤖 Agentic AI Support System

![CI](https://github.com/saeidkh96/agentic-ai-support-system/actions/workflows/ci.yml/badge.svg)

> A production-style multi-agent customer support automation system built with LangGraph, FastAPI, Ollama, ChromaDB and Semantic Retrieval.

![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Production-green)
![LangGraph](https://img.shields.io/badge/LangGraph-MultiAgent-orange)
![Ollama](https://img.shields.io/badge/Ollama-LocalLLM-purple)
![ChromaDB](https://img.shields.io/badge/VectorDB-Chroma-red)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

# 📖 Overview

This project demonstrates how an **Agentic AI System** can automate customer support tickets using multiple collaborating AI agents.

Instead of relying on a single LLM prompt, the system separates responsibilities into specialized agents that perform:

- Ticket understanding
- Ticket classification
- Semantic knowledge retrieval
- Response generation
- Response evaluation
- Retry logic
- Human escalation

The project is designed to resemble a real-world AI engineering architecture rather than a simple chatbot.

---

# ✨ Features

- Multi-Agent Workflow (LangGraph)
- Local LLM using Ollama
- Semantic RAG using ChromaDB
- Sentence Transformers Embeddings
- Automatic Ticket Classification
- Response Evaluation Agent
- Retry Mechanism
- Human Escalation
- FastAPI REST API
- Swagger Documentation
- Configurable with .env
- Structured Logging

---

# 🏗 System Architecture

```
                     User Ticket
                          │
                          ▼
                    Triage Agent
                          │
          ┌───────────────┴───────────────┐
          │                               │
     Human Required?                 Semantic Retrieval
          │                               │
          ▼                               ▼
     Escalation Agent            Chroma Vector Store
                                          │
                                          ▼
                                 Resolution Agent
                                          │
                                          ▼
                                 Evaluator Agent
                              ┌───────────┴───────────┐
                              │                       │
                         Approve                 Retry / Escalate
```

---

# 🧠 Agent Responsibilities

## Triage Agent

Responsible for

- Category detection
- Priority estimation
- Sentiment analysis
- Human escalation decision

---

## Retrieval Agent

Uses semantic search to retrieve relevant knowledge documents.

Technologies

- Sentence Transformers
- ChromaDB
- Cosine Similarity

---

## Resolution Agent

Generates a grounded response using

- User ticket
- Retrieved knowledge
- Previous evaluator feedback (if retry)

---

## Evaluator Agent

Evaluates generated responses according to

- Correctness
- Grounding
- Safety
- Completeness
- Hallucination detection

---

## Escalation Agent

Escalates tickets when

- Human review is required
- No relevant document exists
- Maximum retry count reached

---

# ⚙ Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python |
| API | FastAPI |
| Workflow | LangGraph |
| LLM | Ollama |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| Validation | Pydantic |
| Configuration | .env |
| Logging | Python Logging |

---

# 📁 Project Structure

```text
agentic-support-system/

app/
    agents/
    api/
    graph/
    rag/

data/
    knowledge_base/
    chroma_db/

logs/

tests/

README.md
Dockerfile
docker-compose.yml
requirements.txt
```

---

# 🚀 Workflow

```
START

↓

Triage

↓

Semantic Retrieval

↓

Resolution

↓

Evaluation

↓

Approve
    │
    ├── END
    │
Retry
    │
Resolution

Escalation

↓

END
```

---

# 📚 Knowledge Base

Knowledge is stored as Markdown files.

Example

```
export_errors.md

installation.md

password_reset.md

refund_policy.md
```

Each document is

- Chunked
- Embedded
- Stored in ChromaDB

---

# 🔎 Semantic Retrieval

Embeddings:

```
sentence-transformers/all-MiniLM-L6-v2
```

Vector Database

```
ChromaDB
```

Similarity

```
Cosine Distance
```

---

# 🌐 REST API

## Health

```
GET /api/v1/health
```

Returns

```json
{
    "status":"healthy"
}
```

---

## Process Ticket

```
POST /api/v1/tickets
```

Example

```json
{
    "ticket_id":"ticket-001",
    "ticket_text":"My application crashes when exporting."
}
```

Response

```json
{
    "category":"technical",
    "retrieval_success":true,
    "evaluation_decision":"approve"
}
```

---

# 🖥 Swagger

```
http://localhost:8000/docs
```

---

# ▶ Running

Use Python 3.12 and run these commands from the repository root in a virtual environment.

```bash
python -m pip install -r requirements.txt
python -m app.rag.ingest
```

The first import downloads the embedding model. Repeat the import after editing Markdown files in `data/knowledge_base/`. Each refresh updates the chunks before removing obsolete IDs. An empty source keeps the previous index. Run one refresh at a time.

Start Ollama locally and pull the model configured in `.env`. The default setup uses the following commands.

```bash
ollama pull qwen2.5:7b
python -m uvicorn app.api.main:app --reload
```

Treat an escalated response as a request for human review, even when it contains a draft. The API sets `requires_human` to `true` for every escalation, including missing evidence and exhausted retries.

### Tests

Run `python -m pytest -q tests` after indexing the sample documents. The retrieval tests use the real local index. The workflow tests exercise the API and graph with deterministic model and retrieval substitutes.

For a run without model downloads or a pre-existing index, use the following command.

```bash
python -m pytest -q tests/test_health.py tests/test_validation.py tests/test_ingest.py tests/test_workflow.py
```

---

# 📊 Current Capabilities

✅ Multi-Agent Workflow

✅ Semantic RAG

✅ Local LLM

✅ Human Escalation

✅ Retry Logic

✅ FastAPI

✅ Swagger

---

# 🔮 Future Improvements

- Docker
- PostgreSQL
- LangSmith
- Langfuse
- Authentication
- Streaming Responses
- Tool Calling
- CI/CD
- GitHub Actions
- Unit Tests
- Monitoring Dashboard

---

# 👨‍💻 Author

**Saeid Khalilian**

M.Sc. Computer Science

---

# ⭐ If you like this project

Please consider giving it a star.
