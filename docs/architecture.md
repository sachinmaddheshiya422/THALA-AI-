# THALA System Architecture

## Design goals
Modular bounded contexts; every capability behind a versioned API; provider/model portability; observable and auditable execution; privacy defaults; graceful degradation. Phase 1 is a vertical slice, not a claim that all advanced capabilities exist.

## Logical layers
1. **Experience** — Next.js/React/TypeScript; chat, history, memory controls, agent run timeline, settings. UI calls only the API; secrets stay server-side.
2. **API & identity** — FastAPI REST + WebSocket gateway, authentication, rate limits, request validation, tenant isolation, RBAC and audit middleware.
3. **Conversation** — session lifecycle, message ordering, context assembly, streaming, provider abstraction and safety checks.
4. **Reasoning / agents** — LangGraph workflows as an optional orchestration layer: plan → permission check → execute → verify → summarize. Typed tool registry; dangerous tools require user approval.
5. **Memory** — short-lived Redis context; durable user-approved profile/semantic memory; episodic events; procedural recipes. Retrieval is scoped by user and consent, with provenance and delete/export support.
6. **Knowledge** — upload pipeline (quarantine, type/size validation, malware scan, extraction, chunking, embeddings); RAG with citations; external search adapters with source verification.
7. **Emotional intelligence** — probabilistic signal detector over supplied text/audio transcript; tone policy, not diagnosis. Never represent inferred emotion as fact or emotion simulation as consciousness.
8. **Learning/evaluation** — opt-in feedback, redacted evaluation datasets, offline test harness, candidate changes, human approval and deployment gates. No live self-editing of weights/code/policies.
9. **Data & platform** — PostgreSQL + pgvector, Redis, object storage, secrets manager, structured logs/metrics/traces, CI, Docker, backups and retention jobs.

## Service boundaries (initial deployment can be a modular monolith)
- `identity`: users, sessions, preferences, authorization.
- `conversation`: conversations, messages, model gateway.
- `memory`: memory CRUD, retrieval, export/delete, consent.
- `agent`: runs, steps, approvals, tool registry.
- `knowledge`: files, chunks, citations, search connectors.
- `evaluation`: feedback, test cases, evaluations, proposed improvements.
Keep modules separated by packages and interfaces; split services only when scale/team boundaries justify it.

## Data flow
User request → authenticate/authorize → validate and rate limit → assemble recent context + consented memory → policy/safety checks → model gateway → optional constrained tools (approval gate) → response with citations/uncertainty → persist message and audit metadata → return/stream. Uploaded content is isolated and treated as untrusted input; instructions embedded in documents cannot override system policy.

## Deployment topology
Web client → TLS ingress → stateless API workers → PostgreSQL/pgvector, Redis, private object storage, model provider. Use private networking, managed secrets, encrypted disks/backups, per-environment credentials, least privilege, health probes and centralized redacted telemetry. Local development uses SQLite fallback; production must use PostgreSQL.
