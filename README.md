# THALA — Beyond Traditional AI

A modular, privacy-first AI companion platform. This repository begins with the architecture and Phase 1 vertical slice; later capabilities are explicitly staged rather than simulated.

## Run Phase 1

**API (Python 3.11+)**
```bash
cd services/api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Web (Node 20+)**
```bash
cd apps/web
npm install
npm run dev -- --hostname 0.0.0.0
```
Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `apps/web/.env.local` if needed. Set `OPENAI_API_KEY` and optionally `OPENAI_BASE_URL` / `OPENAI_MODEL` on the API to enable OpenAI-compatible inference. Without a key the API provides a clearly-labelled local demo response; it does not pretend to be a trained assistant.

## Current scope
- Working chat UI, API health, conversation/session creation and message persistence in SQLite for local development.
- Provider abstraction, with compatible hosted LLM support by environment variable.
- Approval-oriented permission model documented; no autonomous external actions or hidden collection.
- PostgreSQL/pgvector production schema and Docker path are documented in `docs/`.

## Product principles
User-controlled memory; transparent simulated emotional tone; no claims of consciousness; least-privilege tool use; explicit approval for consequential actions; evaluation and human-reviewed updates instead of self-modifying production behavior.
