# Database schema (PostgreSQL 16 + pgvector)

All user-owned rows carry `user_id`; enforce tenant isolation with PostgreSQL Row-Level Security in addition to application checks. UUID primary keys, UTC timestamps, soft-delete only where retention requires; hard-delete user data and derived embeddings on request.

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE users (id uuid PRIMARY KEY, email citext UNIQUE, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE user_preferences (user_id uuid PRIMARY KEY REFERENCES users ON DELETE CASCADE, display_name text, locale text, tone text, personality jsonb NOT NULL DEFAULT '{}', memory_consent boolean NOT NULL DEFAULT false, updated_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE conversations (id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, title text, status text NOT NULL DEFAULT 'active', created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now());
CREATE INDEX conversations_user_recent ON conversations(user_id, updated_at DESC);
CREATE TABLE messages (id uuid PRIMARY KEY, conversation_id uuid NOT NULL REFERENCES conversations ON DELETE CASCADE, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, role text NOT NULL CHECK(role IN ('system','user','assistant','tool')), content text NOT NULL, provider text, model text, token_usage jsonb, created_at timestamptz NOT NULL DEFAULT now());
CREATE INDEX messages_ordered ON messages(conversation_id, created_at);
CREATE TABLE memories (id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, kind text NOT NULL CHECK(kind IN ('semantic','episodic','procedural','relationship')), content text NOT NULL, source_message_id uuid REFERENCES messages ON DELETE SET NULL, consented boolean NOT NULL DEFAULT false, sensitivity text NOT NULL DEFAULT 'normal', embedding vector(1536), metadata jsonb NOT NULL DEFAULT '{}', created_at timestamptz NOT NULL DEFAULT now(), expires_at timestamptz);
CREATE INDEX memories_user_kind ON memories(user_id, kind) WHERE consented=true;
CREATE TABLE files (id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, object_key text NOT NULL, filename text NOT NULL, mime_type text NOT NULL, sha256 text NOT NULL, status text NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE document_chunks (id uuid PRIMARY KEY, file_id uuid NOT NULL REFERENCES files ON DELETE CASCADE, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, ordinal int NOT NULL, text text NOT NULL, embedding vector(1536), page_number int, metadata jsonb NOT NULL DEFAULT '{}');
CREATE TABLE agent_runs (id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, conversation_id uuid REFERENCES conversations ON DELETE SET NULL, goal text NOT NULL, status text NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), finished_at timestamptz);
CREATE TABLE agent_steps (id uuid PRIMARY KEY, run_id uuid NOT NULL REFERENCES agent_runs ON DELETE CASCADE, ordinal int NOT NULL, tool_name text, input_redacted jsonb, output_redacted jsonb, status text NOT NULL, approval_required boolean NOT NULL DEFAULT false, approved_at timestamptz, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE feedback (id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, message_id uuid REFERENCES messages ON DELETE SET NULL, rating smallint CHECK(rating BETWEEN 1 AND 5), comment text, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE audit_events (id bigserial PRIMARY KEY, user_id uuid, action text NOT NULL, resource_type text, resource_id uuid, outcome text NOT NULL, metadata jsonb NOT NULL DEFAULT '{}', created_at timestamptz NOT NULL DEFAULT now());
```

Production indexes: HNSW on embeddings; tenant/time indexes; RLS policies using a transaction-scoped `app.user_id`. Encrypt sensitive columns where needed; do not log prompts or file contents by default. Redis keys are namespaced by user and expire. Object storage keys are random, private, and time-limited on download.

Memory types: short-term = expiring Redis conversation context; long-term = user-approved durable items; episodic = interaction event with provenance; semantic = distilled fact/concept; procedural = user-approved task recipe; relationship = preferences/continuity. Each item supports inspect, edit, export, revoke consent and delete.
