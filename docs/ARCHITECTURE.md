# NEXUS AI Architecture

Built by Vinay.

```mermaid
flowchart LR
  User[User / Phone / Browser] --> Frontend[Next.js TypeScript Dashboard]
  Frontend -->|REST| API[FastAPI Backend]
  Frontend -->|WebSocket| API
  API --> Auth[JWT + API Keys]
  API --> Agent[Agent Planner & Executor]
  API --> RAG[Chunking + Embeddings + Semantic Search]
  API --> DB[(PostgreSQL / SQLite local)]
  API --> Redis[(Redis cache / queue-ready)]
  Agent --> Tools[Planner, Search, LLM, Reviewer, Report]
  RAG --> LLM[OpenAI-compatible LLM provider]
  LLM -. labelled fallback .-> Local[Local RAG engine]
```

## Modules

- `backend/app/main.py` — API routes, WebSocket task stream, rate limiting, demo seed.
- `backend/app/models.py` — users, workspaces, projects, documents, chunks, conversations, tasks, steps, API keys and audit logs.
- `backend/app/security.py` — PBKDF2 password hashing, HS256 JWT, hashed API keys and admin authorization.
- `backend/app/rag.py` — deterministic local embeddings, chunking, cosine search and extractive summarization.
- `backend/app/llm.py` — configurable OpenAI-compatible provider with clearly labelled local fallback.
- `backend/app/services.py` — document indexing, semantic search, task planning and audit helpers.
- `frontend/app/page.tsx` — responsive command center, agent timeline, chat, knowledge search, analytics and API keys.

## Honest operating modes

- Without `LLM_API_KEY`, NEXUS uses its local RAG/planning engine and labels the provider as `local` or `local-rag`.
- With an OpenAI-compatible key, chat and agent generation use the configured model.
- SQLite is the zero-setup local database. Docker Compose uses PostgreSQL and Redis.
- Redis is provisioned for cache/queue expansion; the current executor uses FastAPI background tasks so local use stays simple.
