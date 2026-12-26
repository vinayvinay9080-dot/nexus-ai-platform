# NEXUS AI API

Base URL: `http://localhost:8000`  
Interactive OpenAPI docs: `http://localhost:8000/docs`

Built by Vinay.

## Authentication

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

Use `Authorization: Bearer <token>` or `X-API-Key: <key>`.

Demo account:

```text
Email: demo@nexus.ai
Password: demo1234
```

## Workspaces and projects

- `GET/POST /workspaces`
- `GET/POST /projects`

## Knowledge intelligence

- `GET /documents`
- `POST /documents`
- `POST /documents/upload` — PDF, TXT or MD
- `POST /search` — semantic search with scores and sources

## Chat and agents

- `GET /conversations`
- `POST /chat`
- `GET/POST /tasks`
- `POST /tasks/{id}/execute`
- `GET /tasks/{id}`
- `GET /tasks/{id}/report`
- `WS /ws/tasks/{id}`

## Security and admin

- `GET/POST /api-keys`
- `DELETE /api-keys/{id}`
- `GET /admin/stats`
- `GET /admin/audit-logs`
- `GET /health`
- `GET /metrics`
