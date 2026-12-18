# Delivery roadmap and gates

## Phase 1 — dependable chat (now)
Responsive chat; conversation persistence; model gateway; provider configuration; health checks; error states. Gate: API contract tests, no key exposure, provider timeout/retry bounds, clear demo fallback.

## Phase 2 — memory
Schema migration to PostgreSQL/pgvector, Redis, consent UX, inspect/edit/export/delete, retrieval tests and retention. Gate: tenant isolation tests and deletion verification.

## Phase 3 — emotional intelligence & personality
Configurable tone, transparent uncertain emotion cues, opt-in voice transcript signal analysis. Gate: fairness/privacy review; no diagnosis or emotional manipulation.

## Phase 4 — research & documents
Search adapters, source citations, upload quarantine, extraction, RAG. Gate: prompt-injection tests, provenance and source quality checks.

## Phase 5 — planning & tools
LangGraph orchestration, bounded plans, typed allowlisted tools, approvals, retries, idempotency and audit timeline. Gate: threat model and destructive-action approval tests.

## Phase 6 — voice
Streaming STT/TTS, VAD, interruption/cancellation, voice selection, accessible fallback. Gate: explicit recording indicators and retention controls.

## Phase 7 — evaluation & learning
Feedback, offline benchmark, uncertainty/error reports, human-reviewed knowledge updates. Gate: reproducible evaluation; no autonomous production changes.

## Phase 8 — multi-agent collaboration
Specialist agents with scoped context, shared run IDs, budgets and supervisor; no unbounded delegation. Gate: cost/time budgets and adversarial tool tests.

## Phase 9 — hardening & deployment
OIDC, RBAC, rate limiting, encryption, backups, observability, CI/CD, load/security testing, incident response and staged rollout. Gate: privacy review, penetration testing and recovery exercise.

Each phase should ship behind feature flags with migrations, API tests, threat-model updates, metrics and rollback. Never claim capability until its integration and tests exist.
