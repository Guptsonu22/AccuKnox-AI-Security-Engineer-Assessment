# Technical Interview Question Bank (Grounded in Submitted Code & Repositories)

This question bank prepares you for follow-up technical and security probing across **Assignment 1**, **Assignment 2**, **Assignment 3 (`Interview-Accelerator`)**, and your genuine portfolio references (**`Scholarship-Intelligence-Crawler`**, **`agentic-universe-assignment-a`**).

---

## Section A: Assignment 1 — Python, APIs & SQLite

### Q1. Why did you add both `external_id` AND `dedup_fingerprint` as `UNIQUE` columns in `api_to_sqlite.py`?
- **Answer:** An external API's canonical identifier (`key`, e.g., `/works/OL1864988W`) prevents duplicate inserts of the exact same work across repeated runs, while `dedup_fingerprint` (SHA-256 of normalized `title|author|publication_year`) catches duplicates if a fallback API omits `key` or assigns a different ID to identical normalized metadata. Using `ON CONFLICT DO NOTHING` enforces uniqueness atomically inside SQLite rather than relying on check-then-insert application races.

### Q2. In `api_to_sqlite.py` and `csv_to_sqlite.py`, how do you prevent SQL injection?
- **Answer:** Every SQL `INSERT` and `SELECT` uses `sqlite3` parameter binding (`?` placeholders) rather than f-strings or string concatenation. Even if a malicious book title or CSV name contains `"Robert'); DROP TABLE books;--"`, SQLite compiles the SQL AST first and binds the payload purely as a literal text value—explicitly verified in `test_api_to_sqlite.py` and `test_csv_to_sqlite.py`.

### Q3. What happens in `csv_to_sqlite.py` if row 6 has a duplicate email or invalid format—does it abort the whole transaction?
- **Answer:** Validation runs before SQL execution, recording invalid rows in `report.failed_rows` without hitting the database. Valid rows execute `INSERT INTO users (...) VALUES (?, ?, ?) ON CONFLICT(email) DO NOTHING;` inside `with conn:`. Because `ON CONFLICT DO NOTHING` resolves uniqueness conflicts cleanly without raising an unhandled exception or rolling back earlier rows, valid rows commit atomically while duplicate rows report `cursor.rowcount == 0`.

### Q4. Why did you explicitly reject `isinstance(score, bool)` in `student_scores.py` and `api_to_sqlite.py`?
- **Answer:** In Python, `bool` is a subclass of `int` (`isinstance(True, int)` is `True` and `float(True)` is `1.0`). Without an explicit `bool` guard, a malformed JSON boolean (`"score": true` or `"first_publish_year": true`) would silently pass numeric parsing. Checking `isinstance(val, bool)` prevents silent type coercion bugs.

### Q5. Why did you configure `matplotlib.use("Agg")` in `student_scores.py`?
- **Answer:** The `Agg` non-interactive backend renders PNGs purely offscreen without requiring a GUI display server (X11/Tkinter), ensuring deterministic execution in headless CI pipelines, Docker containers, and automated `pytest` suites.

---

## Section B: Your Genuine Portfolio Code (Tasks 4 & 5)

### Q6. Walk through the SSRF protection in `Scholarship-Intelligence-Crawler/backend/app/services/crawling/security.py`. Is there any remaining edge case?
- **Answer:** `validate_url_safety()` restricts schemes to `http`/`https`, blocks cloud metadata hostnames (`169.254.169.254`, `metadata.google.internal`, `localhost`, `.internal`, `.local`), resolves DNS via `socket.getaddrinfo()`, and checks every IPv4/IPv6 result against 20 `RESTRICTED_NETWORKS` CIDRs using `ipaddress`.
- **Honest Production Edge Case (Great Interview Insight):** Standard DNS-check-then-`requests.get()` still has a subtle **TOCTOU / DNS rebinding** window if a malicious DNS server returns a public IP on the first lookup and `127.0.0.1` on the second lookup during HTTP connection—plus HTTP redirects (`302` to `http://169.254.169.254/`) must also be re-validated on each hop with redirects disabled or custom redirect hooks.

### Q7. How does `agentic-universe-assignment-a` deduplicate phone numbers in SQLite while keeping PII encrypted?
- **Answer:** In `solution/crypto/pii.py`, `PIIEngine` uses HKDF-SHA256 to derive two domain-separated 256-bit subkeys from a master secret:
  1. An **HMAC-SHA256 key** to compute a deterministic 64-hex `phone_blind_index` on canonicalized E.164 phone numbers, paired with `UNIQUE (workflow_id, phone_blind_index)` in SQLite for fast $O(\log N)$ exact matching and duplicate merging.
  2. An **AES-256-GCM key** with a fresh random 96-bit `os.urandom(12)` nonce per encryption to store `phone_encrypted` and `customer_name_encrypted` confidentially with integrity authentication (`InvalidTag` detection).

### Q8. Why does `agentic-universe-assignment-a` use `BEGIN IMMEDIATE` and a partial index (`WHERE is_orphan = 1`)?
- **Answer:** SQLite defaults to `DEFERRED` transactions, which start as read transactions and can fail immediately with `SQLITE_BUSY` when later upgrading to a write lock under concurrency (`busy_timeout` isn't always honored during upgrades). `BEGIN IMMEDIATE` acquires the write lock up front cleanly. The partial index `idx_ledger_orphan_matching ... WHERE is_orphan = 1` indexes only unresolved events—keeping the index tiny and making orphan reconciliation fast even as the append-only ledger grows large.

---

## Section C: Assignment 2 — AI Security & Vector Databases

### Q9. How is *indirect* prompt injection different from *direct* prompt injection in a RAG chatbot, and how do you mitigate it?
- **Answer:** In direct injection, the attacker types malicious instructions in the chat box. In **indirect** injection, the malicious payload is hidden inside an external PDF, ticket, email, or webpage retrieved by the RAG pipeline! Mitigations include: separating trusted system policies from `<retrieved_context>` delimiters, stripping hidden/control text during ingestion, never giving the LLM unguarded write/exec tools (least privilege + human confirmation), checking output schemas/XSS before UI rendering, and ensuring pre-filtered ACLs limit who can retrieve which documents.

### Q10. Why is *post-filtering* dangerous in a multi-tenant RAG vector database?
- **Answer:** Two failure modes: (1) **Zero-result recall collapse**—if a query fetches top-10 global vectors and all 10 belong to other tenants, filtering afterward returns 0 results even though valid tenant chunks existed at rank 11+; (2) **Timing/metadata leaks** if post-filtering logic has bugs. Single-stage **payload-aware HNSW pre-filtering** enforces `tenant_id` and RBAC roles derived from verified JWT claims *during* graph traversal.

### Q11. When would you pick `pgvector` over Qdrant, and vice versa?
- **Answer:** Pick **`pgvector`** when the vector corpus is small-to-medium (tens of thousands to ~1M chunks), your team already operates PostgreSQL, and queries require strict ACID transactional consistency, SQL `JOIN`s, or PostgreSQL Row-Level Security with business tables. Pick **Qdrant** when scaling into multi-million chunks with high concurrent QPS, needing single-stage payload-filtered HNSW, scalar/binary quantization to fit vectors in RAM, or hybrid dense+sparse retrieval isolated from OLTP database I/O.

---

## Section D: Assignment 3 — `Interview Accelerator`

### Q12. What happens in `Interview Accelerator` if an external Gemini/OpenAI/Groq call fails mid-interview?
- **Answer:** `ExternalLLMProvider._call_api()` wraps async `httpx` requests (15s timeout) in a `try/except`. On missing keys, non-200 status codes, timeouts, or invalid JSON, it logs a warning and automatically delegates to `DemoProvider`, keeping the interview session functional without crashing the user flow.

### Q13. As an AI Security Engineer, what are the top 3 security weaknesses you noticed in `Interview Accelerator`, and how would you fix them?
- **Answer:**
  1. **Permissive CORS (`backend/main.py`):** `allow_origins=settings.cors_origins_list + ["*"]` combined with `allow_credentials=True` should be restricted to explicit allowlisted origins without `"*"`.
  2. **Missing AuthN/AuthZ on Sessions & Documents:** UUIDs protect against trivial guessing, not unauthorized access if leaked; adding JWT auth + `user_id` ownership verification in every DAO prevents IDOR.
  3. **Regex-Only Prompt Injection Defense (`backend/core/security.py`):** `INJECTION_PATTERNS` only flags obvious phrases in metadata. I would wrap untrusted resume/JD text in strict structural delimiters in LLM prompts, quarantine or reject high-risk inputs, enforce strict Pydantic validation on LLM JSON responses, and add per-IP/user rate limiting.

### Q14. Why did you rate yourself `C` in Deep Learning in Assignment 2?
- **Answer:** Because in my inspected GitHub projects, I have built LLM API integrations, prompt-evaluation pipelines, deterministic scoring engines, and system-level architecture simulations—not custom PyTorch or TensorFlow neural network training loops. Being honest about `C` in Deep Learning while demonstrating `A`/`B` strength in Python, FastAPI, SQL, security controls, and applied LLM orchestration sets accurate expectations and shows integrity.
