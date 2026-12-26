# Deploy NEXUS AI

Built by Vinay.

## Fastest: Docker Compose

```bash
cp .env.example .env
# Edit JWT_SECRET and optional LLM_API_KEY in .env
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs

Demo login: `demo@nexus.ai` / `demo1234`

## Local development without Docker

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

## Production notes

- Use PostgreSQL through `DATABASE_URL`.
- Set a long random `JWT_SECRET`.
- Set exact frontend domains in `CORS_ORIGINS`.
- Store LLM keys only in host environment variables.
- Put the backend behind HTTPS and a reverse proxy.
- Back up PostgreSQL and monitor `/health` and `/metrics`.
