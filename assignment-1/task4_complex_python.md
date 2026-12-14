# Assignment 1 — Task 4: Most Complex Python Implementation

## 1. Evaluation Across Inspected Repositories

After inspecting your genuine Python repositories on GitHub (`Scholarship-Intelligence-Crawler`, `agentic-universe-assignment-a`, `Interview-Accelerator`, `Hiver`, `hrone-attendance-api`, `DXORA`, `Micro-Influencer-Outreach`, `btc-options-straddle`, `WindScope`, and your authored modules in `grochenn-ai-surveillance-system`), two repositories clearly stand out for Python engineering complexity:

| Repository | Key Python Subsystems | Security & Reliability Highlights | Role |
| :--- | :--- | :--- | :--- |
| **[`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler)** | 47+ backend Python modules across FastAPI routes, HTTP crawler, DOM/date/amount extractors, 7-gate deterministic verification engine, lifecycle change detector, and thread-safe scheduler | SSRF guard (`ipaddress` + DNS resolution blocking private/metadata CIDRs), thread synchronization, append-only audit trails | **Primary Recommendation (Most Complex Python Architecture)** |
| [`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a) | 25 Python modules across CLI, cryptographic PII engine, normalizers, idempotent CSV/JSONL ingestion, orphan reconciliation, and deterministic CSV reporting | HKDF-SHA256 key derivation, HMAC-SHA256 blind indexing, AES-256-GCM encryption, `BEGIN IMMEDIATE` WAL transactions | **Runner-Up (Strongest Cryptographic & Data-Pipeline Module)** |
| [`Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator) | FastAPI REST backend, multi-provider LLM abstraction (`DemoProvider`, Gemini, OpenAI, Groq), PDF/DOCX parser, 5-dimension Job Fit engine, adaptive state machine | Upload extension/size validation, control-character sanitization, regex prompt-injection detection | Complementary Full-Stack AI Reference |

> **Honesty Note on `grochenn-ai-surveillance-system`:** While your authored Round-2 modules (`object_intelligence/*`, `person_intelligence/*`) contain clean simulations of SQ8 quantization, HNSW search, Bloom filters, and GDPR RTBF workflows, four Round-1 modules carry `Author: Prince Sahu` and the vector/audit backends are in-memory simulations rather than live database integrations. Therefore, **`Scholarship-Intelligence-Crawler`** is recommended as your strongest genuine, end-to-end authored Python implementation.

---

## 2. Selected Module & Repository Reference

- **Repository:** [`https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler)
- **Author:** Sonu Kumar (`sonugupta411093@gmail.com`)
- **Primary Python Subsystem:** **Deterministic Verification, SSRF-Safe Crawling, and Lifecycle Scheduler Engine**
  - [`backend/app/services/verification/verification_engine.py`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler/blob/main/backend/app/services/verification/verification_engine.py) (303 lines)
  - [`backend/app/services/verification/gates.py`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler/blob/main/backend/app/services/verification/gates.py) (268 lines)
  - [`backend/app/services/verification/scoring_model.py`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler/blob/main/backend/app/services/verification/scoring_model.py) (285 lines)
  - [`backend/app/services/crawling/security.py`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler/blob/main/backend/app/services/crawling/security.py) (86 lines)
  - [`backend/app/services/crawling/scheduler.py`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler/blob/main/backend/app/services/crawling/scheduler.py) (351 lines)

---

## 3. Architecture Overview

The backend is structured as a layered FastAPI + SQLAlchemy service separating transport, security, extraction, verification, and lifecycle management:

```mermaid
flowchart LR
    API["FastAPI Routers<br/>(crawl, extraction, verification, scheduler)"] --> Sched["CrawlScheduler<br/>(Singleton + threading.Lock)"]
    Sched --> Sec["SSRF Guard<br/>(validate_url_safety)"]
    Sec --> HTTP["HTTP Client & Robots.txt<br/>(Throttled Fetch)"]
    HTTP --> Ext["FieldExtractor<br/>(DOM + Verbatim Evidence)"]
    Ext --> Life["ChangeDetector &<br/>LifecycleManager"]
    Life --> Ver["VerificationEngine<br/>(7 Gates + 100-pt Model)"]
    Ver --> DB[("SQLite + SQLAlchemy<br/>Audit & Evidence Tables")]
```

---

## 4. Main Technical Challenges Solved

1. **Preventing SSRF During Autonomous Crawling:**
   Crawling user-configured or discovered URLs creates Server-Side Request Forgery (SSRF) risks against `localhost`, RFC 1918 subnets, or cloud metadata endpoints (`169.254.169.254`). `security.py` mitigates this before fetching by validating `http`/`https` schemes, rejecting `.internal`/`.local` suffixes and prohibited hostnames, resolving DNS via `socket.getaddrinfo()`, and checking every resolved IPv4/IPv6 address against 20 `RESTRICTED_NETWORKS` CIDRs using Python's `ipaddress` module.
2. **Replacing Non-Deterministic AI Confidence with Auditable Verification:**
   Rather than prompting an LLM to invent a confidence score, `VerificationEngine` implements an explicit, repeatable evaluation pipeline that ties every extracted attribute to verbatim HTML snippets (`FieldEvidence`) and deterministic scoring rules.
3. **Concurrency Control in Background Scheduling:**
   Preventing overlapping manual API crawl triggers and scheduled background runs using a thread-safe singleton (`CrawlScheduler`) protected by `threading.Lock()` and `threading.Event()` with explicit `is_running_job` state checks.
4. **Non-Destructive Historical Provenance:**
   Tracking field updates (`ScholarshipChangeHistory`) and historical verification evaluations (`VerificationRecord`) without deleting prior records (`is_latest = False` / `is_current = False`) and without treating transient HTTP fetch failures as field deletions.

---

## 5. Important Algorithms & Core Logic

1. **7-Gate + 100-Point Verification Golden Rule (`VerificationEngine.verify_scholarship`):**
   - Classifies the primary domain (`SourceClassifier`: central/state government, university, corporate CSR, or aggregator).
   - Evaluates evidence quality per field (`SUPPORTED`, `WEAK_EVIDENCE`, `NOT_FOUND`, `CONFLICTING`, `STALE`) and checks cross-field contradictions (e.g., `opening_date > closing_date` or umbrella multi-scheme listings).
   - Executes **7 mandatory gates** (`official_source_gate`, `scholarship_identity_gate`, `field_evidence_gate`, `contradiction_gate`, `freshness_gate`, `application_link_gate`, `lifecycle_gate`).
   - Computes a weighted 100-point score in `DeterministicScoringModel.evaluate()` (`25` official source + `20` identity + `20` critical field evidence + `10` application URL + `10` contextual deadline + `10` freshness + `5` consistency).
   - Enforces the invariant: a scholarship is marked `VERIFIED` **only if** `computed_score >= 95.0` **and** every mandatory gate passes (`PASS` or `NOT_APPLICABLE`) **and** the source is not an aggregator; otherwise it transitions to `REVIEW_REQUIRED` with structured deduction logs serialized to JSON.

2. **DNS-Aware CIDR Filtering (`validate_url_safety`):**
   - Handles both direct IP hostnames (`ipaddress.ip_address`) and domain names (`socket.getaddrinfo`), verifying every returned address record against loopback, link-local, carrier-grade NAT (`100.64.0.0/10`), multicast, and private IPv4/IPv6 ranges. *(Security note for production improvement: pinning the validated IP at socket connection time prevents TOCTOU DNS-rebinding attacks.)*

3. **Cryptographic PII Protection Complement (`agentic-universe-assignment-a/solution/crypto/pii.py`):**
   - Worth highlighting alongside the crawler for an AI Security role: derives separate 256-bit subkeys from a master secret via **HKDF-SHA256** (`au-hmac-blind-index-v1` and `au-aes-gcm-encryption-v1`), computes deterministic **HMAC-SHA256** blind indexes for deduplication without storing plaintext phones, and encrypts sensitive attributes using **AES-256-GCM** with fresh 96-bit `os.urandom(12)` nonces.

---

## 6. Why This Demonstrates Python Programming Ability

- **Modular Decomposition & OOP:** Separates parsing, security validation, scoring rubrics, gate evaluation, scheduling, and persistence into clean, single-responsibility classes and dataclasses (`CriterionScore`, `VerificationScoreResult`, `GateEvaluationResult`).
- **Standard Library & Security Mastery:** Uses `ipaddress`, `socket`, `threading`, `datetime`, `urllib.parse`, `json`, `hashlib`, `hmac`, and `cryptography` purposefully rather than fragile string hacks.
- **Automated Verification:** Backed by a dedicated test suite (`backend/tests/`, including `test_crawling_security.py`, `test_verification_engine.py`, `test_change_detection.py`, and `test_crawler_service.py`), proving the code was engineered to be testable and deterministic.
