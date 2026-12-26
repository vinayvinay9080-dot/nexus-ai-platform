<div align="center">

<img src="./assets/banner.svg" alt="NEXUS AI by Vinay" width="100%" />

# 🧠 NEXUS AI

### Autonomous Intelligence Platform

**👑 Built by Vinay 👑**  
B.Tech CSE • CMR University, Bangalore

[![Next.js](https://img.shields.io/badge/Next.js-TypeScript-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com)

</div>

---

## 🌟 Overview

NEXUS AI is a full-stack autonomous intelligence platform built by **Vinay**. It accepts natural-language instructions, breaks complex work into steps, searches uploaded knowledge with semantic retrieval, executes approved workflows in the background, streams progress, and exports reports.

It is designed as a real portfolio product: authenticated dashboard, workspaces, projects, document intelligence, RAG chat, agent orchestration, API keys, audit logs, analytics, Docker deployment and automated tests.

## ✨ Implemented Features

- 🤖 **Agent orchestration** — multi-step planner with tool-labelled execution steps
- ⚡ **Real-time monitoring** — live task timeline, progress and WebSocket endpoint
- 📄 **Document intelligence** — paste text or upload PDF/TXT/MD
- 🔎 **Semantic search** — chunking, local embeddings and cosine ranking with sources
- 💬 **RAG chat workspace** — conversation history and grounded answers
- 🧩 **Configurable LLM** — OpenAI-compatible provider through environment variables
- 🏠 **Local fallback** — clearly labelled local RAG/planning engine when no LLM key is configured
- 👥 **Workspaces and projects** — organize intelligence work by goal
- 🔐 **Authentication** — registration, login, JWT and admin role
- 🔑 **API key management** — create, list and revoke hashed API keys
- 🧾 **Audit logs** — important actions are recorded
- 🚦 **Rate limiting** — per-client request protection
- 📊 **Analytics dashboard** — animated charts and platform statistics
- 📤 **Exportable reports** — Markdown task reports
- 📱 **Responsive premium UI** — dark futuristic dashboard for phone and desktop
- 🐳 **Docker Compose** — frontend, backend, PostgreSQL and Redis
- ✅ **Automated tests** — backend integration tests and frontend production build; CI workflow template included in `docs/github-actions-ci.yml`

## 🏗️ Architecture

```mermaid
flowchart LR
  User --> Frontend[Next.js Dashboard]
  Frontend -->|REST + WebSocket| API[FastAPI]
  API --> Agent[Agent Planner / Executor]
  API --> RAG[RAG + Semantic Search]
  API --> DB[(PostgreSQL)]
  API --> Redis[(Redis)]
  RAG --> LLM[Configurable LLM Provider]
```

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, TypeScript, Tailwind CSS, Framer Motion, Recharts |
| Backend | Python, FastAPI, SQLAlchemy, WebSockets, background tasks |
| Database | PostgreSQL in Docker, SQLite for zero-setup local development |
| Cache / queue-ready | Redis |
| AI | RAG, local embeddings, OpenAI-compatible LLM integration |
| DevOps | Docker, Docker Compose, GitHub Actions |
| Testing | Pytest, Next.js production build |

## 🚀 Quick Start with Docker

```bash
git clone https://github.com/vinayvinay9080-dot/nexus-ai-platform.git
cd nexus-ai-platform
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`

Demo login:

```text
Email: demo@nexus.ai
Password: demo1234
```

## 💻 Local Development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

## 🤖 Enable a Real LLM Provider

Set these environment variables on the backend host:

```env
LLM_PROVIDER=openai-compatible
LLM_API_KEY=your-secret-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

Never commit real keys. Without a key, NEXUS still works with its labelled local RAG/planning engine.

## 🧪 Tests

```bash
cd backend
pytest -q

cd ../frontend
npm run build
```

## 📁 Repository Structure

```text
nexus-ai-platform/
├── .github/workflows/ci.yml
├── assets/banner.svg
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── llm.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── rag.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── services.py
│   ├── tests/test_api.py
│   ├── Dockerfile
│   └── requirements.txt
├── docs/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   └── DEPLOYMENT.md
├── frontend/
│   ├── app/
│   ├── lib/api.ts
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .env.example
├── CONTRIBUTING.md
└── LICENSE
```

## 🔐 Security

- Passwords are hashed with PBKDF2-HMAC-SHA256 and unique salts.
- JWTs are HMAC-signed and expire.
- API keys are shown once and stored only as SHA-256 hashes.
- Upload size and file readability are validated.
- Rate limiting and security headers are enabled.
- Secrets belong only in environment variables.

## 🗺️ Roadmap

- External vector database adapter such as pgvector/Qdrant
- Redis-backed distributed worker queue
- Team invitations and role-based workspace permissions
- More agent tools: web research, code execution sandbox, calendar and email
- Streaming token responses
- Screenshot gallery and hosted public demo

## 👑 Author

**Vinay** — B.Tech CSE student at CMR University, Bangalore.  
GitHub: [@vinayvinay9080-dot](https://github.com/vinayvinay9080-dot)  
Instagram: [@itzzvinay24](https://www.instagram.com/itzzvinay24/)

## 📄 License

MIT License.
