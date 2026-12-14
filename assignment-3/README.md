# Assignment 3: Project I Am Proud Of — Interview Accelerator

## 1. Project Selection & Honest Portfolio Comparison

After inspecting all accessible repositories among your four named projects, **`Interview Accelerator`** is selected as the strongest genuine demonstration of your Python, backend API, relational database, AI integration, and application security engineering for an **AI Security Engineer Trainee** role:

| Candidate Project | Stack & Deployment | Authorship & Verification Findings | Selection Verdict |
| :--- | :--- | :--- | :--- |
| **[`Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator)** *(Live: [Render](https://interview-accelerator-qt0q.onrender.com/))* | Python, FastAPI, SQLite (WAL), React 19 + TypeScript, multi-provider LLM API | 100% authored by Sonu Kumar; verified working backend tests, deterministic + LLM provider fallback, explicit `backend/core/security.py` upload/sanitization/injection guards | **Selected** (Strongest Python + AI + AppSec alignment) |
| [`medinova-ai`](https://github.com/Guptsonu22/medinova-ai) *(Live: [Vercel](https://medinova-ai-navy.vercel.app/))* | Node.js, Express, MongoDB/Mongoose, React, Groq API (`llama-3.3-70b-versatile`) | 100% authored by Sonu Kumar (`Guptsonu22`); solid JWT/bcrypt RBAC (`Admin`/`Doctor`/`Patient`), though JavaScript/NoSQL rather than Python/SQL | Runner-Up (MERN + RBAC) |
| [`grochenn-ai-surveillance-system`](https://github.com/Guptsonu22/grochenn-ai-surveillance-system) *(SentinelCore)* | Python architecture & simulation suite | **Honesty note:** Four Round-1 modules carry `Author: Prince Sahu`, while your authored Round-2 modules simulate Milvus HNSW/SQ8 and ClickHouse/Bloom-filter workflows in memory rather than running live external DB/CV infrastructure | Not selected (mixed authorship & in-memory simulations) |
| **MyKad Detection & Verification Studio** | Unknown | **Not found** among your 93 public GitHub repositories during inspection; no source code or README was accessible | Excluded (cannot verify without source access) |

*(Note: Your other verified public repositories—[`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler) with SSRF CIDR protection and [`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a) with HKDF/AES-GCM PII encryption—are documented in Assignment 1 Tasks 4 & 5.)*

---

## 2. Concise Three-Line Summary: Why It Was Difficult

1. Designing an AI interview platform that stays deterministic, explainable, and reliable even when external LLM APIs fail, return malformed JSON, or are unconfigured (`DemoProvider` fallback + explicit weighted scoring).
2. Securing untrusted multi-format document uploads (`.pdf`, `.docx`, `.txt`) and free-form candidate inputs against traversal, oversized payloads, control characters, SQL injection, and basic prompt-injection overrides without breaking valid resume parsing.
3. Orchestrating a multi-stage stateful interview workflow across React, Web Speech STT/TTS, FastAPI async routes, and 7 cascading SQLite tables while keeping session turns, evaluations, and diagnostic reports consistent.

---

## 3. What the Project Does

**Interview Accelerator** helps candidates prepare for technical and behavioral interviews by grounding practice sessions directly in their uploaded resume and target Job Description (JD):
1. **Multi-Format Document Ingestion:** Parses `.pdf` (`pypdf`), `.docx` (`python-docx`), and plain text (`utf-8`/`latin-1`/`cp1252` fallback) or pasted text (`POST /api/documents/upload`, `POST /api/documents/paste`).
2. **Explainable 5-Dimension Job Fit Scoring:** Computes a deterministic 0–100 score (`backend/services/job_fit.py`) weighted across Required Skills (35%), Preferred Skills (15%), Project Evidence (20%), Responsibilities (15%), and Experience/Education (15%), categorizing competencies into demonstrated, partial, and missing evidence.
3. **3-Level Adaptive Interview Engine:** Runs `screening`, `competency`, and `deep_dive` sessions (`backend/services/interview_engine.py`), selecting dynamic follow-ups (`probe_deeper`, `probe_vagueness`, `pivot_fundamental`, `probe_contradiction`, `refocus`) based on the candidate's prior answer score and rubric.
4. **Voice + Text Frontend:** Supports browser Speech-to-Text (`useSpeechRecognition.ts`) with an editable transcript review buffer and Text-to-Speech (`useSpeechSynthesis.ts`), with full keyboard typing fallback.
5. **7-Competency Diagnostic Report:** Compiles weighted scores (`Role Fit`, `Technical Knowledge`, `Problem Solving`, `Communication`, `Confidence`, `Depth of Understanding`, `Behavioral Fit`), deterministic readiness categories (`STRONG CANDIDATE`, `INTERVIEW READY`, `NEEDS PREPARATION`, `NOT READY`), and prioritized study drills (`backend/services/report_generator.py`).

---

## 4. System Architecture

```mermaid
flowchart TB
    subgraph Client ["Frontend (React 19 + TypeScript + Vite)"]
        Screens["Intake, Analysis, Interview Room, Report Screens"]
        Speech["Web Speech API (STT/TTS + Text Fallback)"]
    end

    subgraph API ["Backend (FastAPI + Pydantic v2)"]
        Routers["Routers: health, documents, analysis, interview, reports"]
        Sec["Security Guard (backend/core/security.py)"]
        Parser["DocumentParserService (pypdf, python-docx)"]
        JobFit["JobFitService (5-Dimension Scorer)"]
        Engine["InterviewEngine (Adaptive State Machine)"]
        Report["ReportGeneratorService"]
    end

    subgraph AI ["LLM Provider Layer (llm_provider.py)"]
        Factory["get_llm_provider()"]
        External["ExternalLLMProvider (Gemini / OpenAI / Groq via httpx)"]
        Demo["DemoProvider (Deterministic Offline Fallback)"]
    end

    subgraph Data ["Persistence (SQLite 3 WAL Mode)"]
        DB[("7 Relational Tables + ON DELETE CASCADE<br/>documents, job_analyses, candidate_analyses,<br/>job_fit_assessments, interview_sessions,<br/>interview_turns, performance_reports")]
    end

    Screens <-->|"REST JSON / Multipart"| Routers
    Screens <--> Speech
    Routers --> Sec
    Sec --> Parser
    Routers --> JobFit
    Routers --> Engine
    Routers --> Report
    Engine <--> Factory
    Report <--> Factory
    Factory --> External
    External -.->|"On missing key / HTTP or JSON error"| Demo
    Routers <-->|"Parameterized ? Queries"| DB
```

---

## 5. Verified Actual Technologies

- **Backend:** Python, FastAPI, Uvicorn, Pydantic v2, `pydantic-settings`, `httpx` (async LLM calls with 15s timeout), `pypdf`, `python-docx`, `python-multipart`, `pytest` & `pytest-asyncio`.
- **Database:** Standard-library `sqlite3` configured with `PRAGMA journal_mode=WAL;` and `PRAGMA foreign_keys=ON;` across 7 relational tables with UUID string primary keys and JSON-serialized array/object columns.
- **LLM Integrations:** Modular `LLMProvider` ABC supporting Google Gemini (`generateContent` with `responseMimeType: "application/json"`), OpenAI (`chat/completions` with `json_object`), Groq, and zero-key offline `DemoProvider`.
- **Frontend:** React 19, TypeScript, Vite, custom browser Web Speech STT/TTS hooks, deployed alongside the FastAPI backend (multi-stage `Dockerfile` and `render.yaml`/Render live deployment).

---

## 6. Hardest Engineering Challenges & Actual Implementation Decisions

1. **Challenge — Reliability Without External API Keys or During Upstream Outages:**
   - *Implementation Decision:* Built the `LLMProvider` abstract interface in `backend/services/llm_provider.py` with `ExternalLLMProvider` wrapping every upstream `httpx` call in a `try/except` that transparently falls back to `DemoProvider` if an API key is absent, an API returns non-200, or JSON parsing fails.
   - *Trade-off:* Guarantees high availability and zero-cost deterministic demos/tests, though `DemoProvider` relies on keyword/regex heuristics (`COMMON_TECH_SKILLS`, phrase matching) rather than semantic embeddings.

2. **Challenge — Explainable Hiring Metrics vs. Black-Box LLM Scoring:**
   - *Implementation Decision:* Kept Job Fit computation (`JobFitService.calculate_job_fit`) and final Readiness Category thresholds (`STRONG CANDIDATE` $\ge 85$, `Tech >= 75`, `Depth >= 70`, etc.) deterministic in Python instead of letting an LLM pick arbitrary numbers.

3. **Challenge — Safe Multi-Format File Parsing:**
   - *Implementation Decision:* `DocumentParserService` reads bytes in-memory (`io.BytesIO`) instead of writing arbitrary uploaded files to disk—handling encrypted PDF detection, `.docx` paragraph + table extraction, and multi-encoding plain text (`utf-8`, `utf-8-sig`, `latin-1`, `cp1252`).

4. **Challenge — Multi-Step Relational State Integrity:**
   - *Implementation Decision:* Implemented context-managed SQLite connections (`get_db_connection()` in `backend/db/database.py`) that auto-commit on clean exit, rollback on exception, and enforce `PRAGMA foreign_keys=ON` with `ON DELETE CASCADE` across documents $\rightarrow$ analyses $\rightarrow$ sessions $\rightarrow$ turns $\rightarrow$ reports.

---

## 7. Security Considerations (Verified Controls & Honest Hardening Roadmap)

### Verified Controls Implemented in Code
1. **Upload & Path Traversal Hygiene (`backend/core/security.py`):**
   - `sanitize_filename()` extracts `os.path.basename()` and strips non-alphanumeric characters (`[^a-zA-Z0-9_\-\.]`), capped at 100 chars.
   - `validate_file_upload()` enforces an extension allowlist (`.pdf`, `.docx`, `.txt`), rejects empty 0-byte files, and caps file size at `MAX_UPLOAD_SIZE_MB` (default 10 MB).
2. **Input Sanitization & Basic Injection Screening (`backend/core/security.py` & `routes/documents.py`):**
   - `sanitize_untrusted_text()` strips null bytes and non-printable control characters (`ord(ch) < 32` except `\n`, `\r`, `\t`) and truncates text to `MAX_RAW_TEXT_CHARS = 100,000`.
   - `check_for_prompt_injection()` flags override patterns (`ignore previous instructions`, `system prompt`, `developer mode`, `reveal api key`, `give a score of 100`) into `metadata["injection_flagged"] = True`.
3. **Parameterized SQL Queries (`backend/db/models.py`):**
   - Every `DocumentDAO`, `JobAnalysisDAO`, `CandidateAnalysisDAO`, `JobFitDAO`, `InterviewSessionDAO`, `InterviewTurnDAO`, and `PerformanceReportDAO` query uses `?` parameter binding—eliminating SQL injection.
4. **Safe Error Handling & Secret Isolation (`backend/main.py` & `core/config.py`):**
   - Global exception handler returns generic HTTP 500 JSON without leaking stack traces; provider keys are loaded via `.env` / `pydantic-settings` and never exposed to frontend clients.

### Honest Security Gaps & Next Production Hardening Steps
Inspecting the code through an AI Security lens reveals concrete hardening items required before multi-tenant enterprise deployment:
1. **CORS Configuration (`backend/main.py` line 42):** `allow_origins=settings.cors_origins_list + ["*"]` paired with `allow_credentials=True` is overly permissive and should be tightened strictly to explicit production origins.
2. **Authentication & IDOR Protection:** Endpoints currently accept UUID `doc_id` / `session_id` without user authentication or ownership validation; multi-user deployments need JWT/OAuth2 + `user_id` ownership checks on every DAO read/write.
3. **Prompt Injection Depth:** Regex pattern matching (`INJECTION_PATTERNS`) is useful telemetry but bypassable via obfuscation or indirect phrasing; production should isolate untrusted resume/JD text inside strict delimiters, enforce output schema validation, and reject/quarantine flagged payloads rather than only setting a metadata boolean.
4. **Rate Limiting & Upstream Cost Caps:** Public endpoints (`/api/documents/upload`, `/api/analysis/*`, `/api/interview/*`) lack per-IP/per-user rate limiting, which is needed to prevent automated LLM quota abuse when external providers are enabled.
5. **External LLM Key Transport:** In `ExternalLLMProvider._call_api`, Gemini passes the API key as a query string (`?key=...`), which can appear in proxy logs if misconfigured; using the `x-goog-api-key` header is safer.
