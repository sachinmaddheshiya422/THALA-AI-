# API contract (v1)
Base path `/v1`; JSON; bearer auth in production; UUIDs; RFC 7807-style errors; request IDs and idempotency keys for mutations.

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | readiness and dependency status |
| POST | `/conversations` | create session |
| GET | `/conversations` | list caller's sessions |
| GET | `/conversations/{id}/messages` | paginated transcript |
| POST | `/conversations/{id}/messages` | user turn; response includes provider and run metadata |
| WS | `/v1/ws/conversations/{id}` | token-authenticated streaming, events: `delta`, `completed`, `error` |
| GET/POST/PATCH/DELETE | `/memories` | user-controlled memory CRUD; consent required to persist |
| GET | `/memories/export` | portable JSON export |
| POST | `/files` | upload; quarantine/extract/index asynchronously |
| POST | `/research` | cited web research request |
| POST | `/agent-runs` | create bounded plan/run; returns approval-required steps |
| POST | `/agent-runs/{id}/steps/{step}/approval` | explicit approval/rejection |
| GET | `/agent-runs/{id}` | timeline/status |
| POST | `/messages/{id}/feedback` | opt-in feedback |
| GET/PATCH | `/preferences` | personality, locale, voice and consent controls |

Phase 1 currently implements `/health`, conversation creation/list, messages and a basic sync chat response. Other routes are planned, not represented as live.
