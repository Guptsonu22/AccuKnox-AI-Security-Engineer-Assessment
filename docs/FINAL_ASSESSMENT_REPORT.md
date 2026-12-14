# AccuKnox AI Security Engineer Trainee — Final Technical Assessment Report

**Candidate:** Sonu Kumar  
**Email:** sonugupta411093@gmail.com  
**Education:** B.Tech Information Technology (2026 Graduate)  
**Target Role:** AI Security Engineer Trainee — AccuKnox India Private Limited  
**Repository:** `AccuKnox-AI-Security-Engineer-Assessment`  

---

## Executive Summary

This consolidated assessment report presents complete, tested implementations and verified technical analyses across all three recruitment assignments:

1. **Assignment 1 (Python & Database):** Three modular, PEP 8–compliant Python CLI programs (`api_to_sqlite.py`, `student_scores.py`, `csv_to_sqlite.py`) validated by 14 automated `pytest` tests, paired with verified repository evaluations of [`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler) (Task 4) and [`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a) (Task 5).
2. **Assignment 2 (AI, ML & LLM):** An evidence-calibrated capability self-assessment (`LLM: A | AI: B | ML: B | Deep Learning: C`), a 12-component LLM Chatbot + RAG architecture with 9 OWASP-aligned AI security risks & mitigations, and a beginner-to-intermediate Vector Databases guide comparing 6 engines with a justified enterprise VPC Qdrant selection.
3. **Assignment 3 (Project I Am Proud Of):** Selection and technical/security deep-dive of [`Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator) (live on Render), transparently comparing all accessible named projects and documenting both implemented controls and production hardening priorities.

---

## Assignment 1: Python Programming & Database

### Overview & Assumptions
- **Environment:** Python 3.14 (isolated `.venv`), `requests`, `matplotlib` (`Agg` headless backend), `sqlite3`, and `pytest`.
- **Security Posture:** Zero hardcoded credentials, parameterized `?` SQL placeholders across every query, strict input/schema validation, explicit transaction contexts (`with conn:`), and synthetic RFC 2606 example data in CSV/JSON fixtures.

### Task 1: REST API Book Ingestion (`assignment-1/api_to_sqlite.py`)
- **Problem Statement:** Fetch books containing title, author, and publication year from a live REST API, parse JSON safely, persist deduplicated records into SQLite inside transactions, and display stored records.
- **API Choice & Limitation Handling:** Uses the Open Library Search API (`https://openlibrary.org/search.json`, requesting `key,title,author_name,first_publish_year`). Because live bibliographic records occasionally omit `first_publish_year` or `author_name`, `parse_book_item()` validates every field strictly and logs/counts incomplete records in `IngestionReport.skipped_details` rather than fabricating years.
- **Database Schema (`books` table):**
  - `id INTEGER PRIMARY KEY AUTOINCREMENT`
  - `external_id TEXT NOT NULL UNIQUE`
  - `dedup_fingerprint TEXT NOT NULL UNIQUE` (SHA-256 of normalized `title|author|publication_year`)
  - `title TEXT NOT NULL`, `author TEXT NOT NULL`
  - `publication_year INTEGER NOT NULL CHECK (publication_year BETWEEN 1000 AND 2100)`
  - `source_api TEXT NOT NULL`, `created_at TEXT NOT NULL`
  - Index: `idx_books_year` on `publication_year`
- **Deduplication & Error Handling:** Catches `requests.Timeout`, `requests.RequestException`, invalid JSON (`ValueError`), non-object payloads, and `sqlite3.Error`; uses `INSERT ... ON CONFLICT DO NOTHING` inside a single SQLite transaction.

### Task 2: Student Scores Analytics & Bar Chart (`assignment-1/student_scores.py`)
- **Problem Statement:** Retrieve student test-score JSON from an API, validate entries, compute per-student scores, average, highest, and lowest (including ties), and export a labeled Matplotlib bar chart PNG.
- **API & Reproducible Fallback Design:** Supports any HTTP endpoint via `--api-url` / `STUDENT_SCORES_API_URL` (tested against an ephemeral HTTP server in `pytest`) and falls back transparently to `sample_data/student_scores.json` when no live API URL is reachable unless `--strict-api` is set.
- **Validation & Edge Cases:** Rejects empty arrays (`EmptyDatasetError`), non-string/empty names, `bool` values (`isinstance(val, bool)`), `NaN`/`Inf`, and scores outside `[0, max_score]`.
- **Visualization:** Renders `assignment-1/outputs/student_scores.png` via Matplotlib `Agg`, highlighting highest (green) and lowest (red) bars, annotating exact bar values, and drawing a dashed horizontal line for overall average (`83.07` on the 7-student sample dataset).

### Task 3: CSV User Import into SQLite (`assignment-1/csv_to_sqlite.py`)
- **Problem Statement:** Extract `name` and `email` from `sample_data/users.csv`, validate inputs, insert valid users into SQLite transactionally, handle duplicate emails cleanly, and report successes and failures.
- **Validation & Deduplication:** Normalizes names (whitespace collapse, control-char rejection, max 120 chars) and emails (trim + lowercase, consecutive-dot rejection, regex format validation, max 254 chars). Enforces uniqueness via `email TEXT NOT NULL UNIQUE` and `INSERT ... ON CONFLICT(email) DO NOTHING` so duplicate emails within the CSV or across repeated runs are safely counted without rolling back valid rows.
- **Sample Input & Output:** Against `sample_data/users.csv` (11 data rows), inserts 5 valid users, skips 2 duplicates, and rejects 4 invalid rows with line-level reasons.

### Task 4: Most Complex Genuine Python Implementation
- **Selected Repository:** [`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler) (`backend/app/services/verification/verification_engine.py`, `gates.py`, `scoring_model.py`, `backend/app/services/crawling/security.py`, `scheduler.py`).
- **Key Engineering Highlights:**
  - **SSRF Security Guard (`security.py`):** Blocks unsafe schemes, cloud metadata hostnames, and 20 restricted IPv4/IPv6 CIDRs after DNS resolution via `socket.getaddrinfo()` and `ipaddress`.
  - **Deterministic 7-Gate Verification (`verification_engine.py`):** Evaluates evidence quality (`SUPPORTED`, `WEAK_EVIDENCE`, `NOT_FOUND`, `CONFLICTING`, `STALE`), runs 7 mandatory gates, scores a 100-point rubric, and requires `score >= 95.0` AND all gates passing before granting `VERIFIED`.
  - **Concurrency Safety (`scheduler.py`):** Thread-safe singleton using `threading.Lock()` and `threading.Event()` to reject overlapping crawl jobs.
  - **Complementary Security Module:** [`agentic-universe-assignment-a/solution/crypto/pii.py`](https://github.com/Guptsonu22/agentic-universe-assignment-a/blob/main/solution/crypto/pii.py) implementing HKDF-SHA256 subkey derivation, HMAC-SHA256 blind indexing, and AES-256-GCM encryption.

### Task 5: Most Complex Genuine Database Implementation
- **Selected Repository:** [`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a) (`solution/db/schema.py`, `connection.py`, `ingestion/lead_ingestor.py`, `reconciler.py`, `reporting/call_facts.py`).
- **Key Database Engineering Highlights:**
  - **8 Normalized Tables** with foreign keys enforced (`PRAGMA foreign_keys = ON`), composite primary keys (`(workflow_id, code)`, `(scope, metric_key)`), `CHECK` constraints, and `UNIQUE (workflow_id, phone_blind_index)`.
  - **8 Targeted Indexes:** Including composite covering indexes, a **partial index** (`WHERE is_orphan = 1`), and an **expression index** (`date(occurred_at_ist)`).
  - **Transactions & SQL Sophistication:** WAL mode + `BEGIN IMMEDIATE` write-lock safety, SHA-256 file-level idempotency, `ON CONFLICT DO UPDATE` metric counters, two-pass correlated `UPDATE ... WHERE EXISTS` orphan reconciliation, `LEFT JOIN` analytics, and encrypted/blind-indexed PII storage.

### Assignment 1 Limitations & Future Improvements
- **Task 1:** Single-query search without pagination cursoring; production extensions could paginate Open Library results and normalize author entities into a separate `authors` join table.
- **Task 2:** Relies on JSON sample fallback when no external student-scores URL is configured; production usage should authenticate to an institutional LMS/grading endpoint over HTTPS.
- **Task 3:** Single-file batch import; large multi-million-row CSVs would benefit from chunked `executemany()` batching and dead-letter CSV export.

---

## Assignment 2: AI, Machine Learning & LLM

### Question 1: Evidence-Based Self-Assessment
- **Large Language Models (LLM): `A`** *(Application & API integration: multi-provider clients, JSON output enforcement, prompt-injection checks, LLM evaluation in `Interview-Accelerator`, `medinova-ai`, `Hiver`; fine-tuning/RLHF remains `B`/`C`).*
- **Artificial Intelligence: `B`** *(Rule/state-machine systems in `Scholarship-Intelligence-Crawler` and `Interview-Accelerator`, plus architectural simulation modules in `grochenn-ai-surveillance-system`).*
- **Machine Learning: `B`** *(Applied TF-IDF + KMeans intent clustering, baselines, and leakage verification scripts in `Hiver`).*
- **Deep Learning: `C`** *(Honest gap: conceptual understanding only; no custom PyTorch/TensorFlow neural model training pipelines verified in inspected repositories).*

*(Full rubric expectations and 4 technical verification questions are in `assignment-2/README.md`.)*

### Question 2: LLM Chatbot Architecture & AI Security Risks
- **Architecture:** Covers Frontend (SSE/React + DOMPurify), API Gateway/WAF, OIDC/JWT + RBAC, FastAPI Orchestrator, Input Guard/PII Redaction, Conversation Store (Postgres/Redis), Context Token Budgeter, Embedding Service, Vector DB (filtered HNSW), RAG Grounding/Reranker, Prompt Templates, LLM Provider API, Output Validation, and Redacted OpenTelemetry/Audit Logs.
- **9 AI Security Risks & Mitigations:** Prompt Injection, Sensitive Information Leakage, Insecure Output Handling, Excessive Agency, Unauthorized Data Access, Data Poisoning, Model Abuse, Rate Limiting, and Secure API Key Management—detailed with mechanisms and controls in `assignment-2/llm_chatbot_architecture.md`.

### Question 3: Vector Databases & Enterprise RAG Selection
- **Foundations:** Explains vectors, Transformer embeddings, semantic vs. keyword search, cosine similarity vs. Euclidean ($L_2$) distance, ANN, HNSW (`M`, `efConstruction`, `efSearch`), pre- vs. post-filtering, and SQL vs. Vector DB trade-offs.
- **6-Engine Comparison:** Evaluates **FAISS**, **ChromaDB**, **Pinecone**, **Weaviate**, **Qdrant**, and **pgvector**.
- **Enterprise Scenario Selection:** Recommends **self-hosted Qdrant in private VPC/Kubernetes** for a 2.5M-chunk internal knowledge chatbot requiring strict department RBAC and zero third-party cloud egress (citing single-stage payload-filtered HNSW, SQ8 4x RAM reduction, and hybrid dense+sparse retrieval), while explaining clearly when `pgvector` or managed engines would be preferable instead.

---

## Assignment 3: Project I Am Proud Of — `Interview Accelerator`

- **Repository:** [`https://github.com/Guptsonu22/Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator) | **Live URL:** [`https://interview-accelerator-qt0q.onrender.com/`](https://interview-accelerator-qt0q.onrender.com/)
- **Why Selected:** 100% Sonu-authored full-stack Python (FastAPI + SQLite WAL) + React 19/TypeScript AI platform with live cloud deployment, automated `pytest` tests, deterministic fallback engineering, and implemented AppSec/AI-security controls. *(Comparison against `MediNova AI`, `SentinelCore`, and inaccessible `MyKad Detection & Verification Studio` is documented in `assignment-3/README.md`.)*
- **3-Line Difficulty Summary:**
  1. Keeping AI workflows deterministic and fault-tolerant via `DemoProvider` fallback and mathematical scoring rubrics when external LLM APIs fail or lack keys.
  2. Defending untrusted `.pdf`/`.docx`/`.txt` uploads and free-form inputs against path traversal, oversized files, control characters, SQL injection, and basic prompt overrides.
  3. Coordinating stateful multi-turn interviews across browser Web Speech STT/TTS, async FastAPI routes, and 7 cascading SQLite tables.
- **Security Findings:** Verified implemented controls (`backend/core/security.py`, `?` SQL bindings, WAL + FK enforcement, generic 500 error masking) plus a candid 5-point hardening roadmap (tightening CORS from `+ ["*"]`, adding JWT session ownership/IDOR checks, rate limiting, structural prompt isolation, and header-based Gemini auth).

---

## Verification & Execution Summary

*(Exact command transcripts, `pytest` results, and database/chart outputs are recorded in [`docs/EXECUTION_EVIDENCE.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/docs/EXECUTION_EVIDENCE.md).)*
