# AccuKnox AI Security Engineer Trainee — 4-Minute Video Presentation Script

**Target Duration:** ~4 minutes (~540 words at ~135 WPM)  
**Presenter:** Sonu Kumar  

---

### [0:00 – 0:30] Introduction (~65 words)
> **[Visual: Title slide / GitHub repo `AccuKnox-AI-Security-Engineer-Assessment`]**
>
> "Hello AccuKnox team, I'm Sonu Kumar, a 2026 B.Tech IT graduate. Today I'm walking through my completed assessment for the AI Security Engineer Trainee role. My goal across all three assignments was simple: write clean, defensive Python and SQLite code, verify everything with automated tests, document architectural trade-offs honestly—especially around AI security—and highlight genuine code from my GitHub portfolio without fabricating anything."

---

### [0:30 – 1:45] Assignment 1: Python, SQLite & Real Portfolio Code (~170 words)
> **[Visual: Show `assignment-1/` scripts, live terminal test output (`14 passed`), and `student_scores.png`]**
>
> "Starting with Assignment 1, I built three modular Python programs backed by 14 automated `pytest` tests.
> - First, `api_to_sqlite.py` fetches live book metadata from the Open Library REST API using `requests`, validates titles, authors, and publication years, and stores records in SQLite inside a transaction using parameterized queries. To prevent duplicates reliably across runs, I combined canonical work IDs with a normalized SHA-256 metadata fingerprint and `ON CONFLICT DO NOTHING`.
> - Second, `student_scores.py` retrieves student score JSON from an HTTP endpoint—with a transparent, reproducible sample fallback if offline—validates numeric bounds and empty datasets, computes average, highest, and lowest scores, and saves a labeled Matplotlib PNG chart.
> - Third, `csv_to_sqlite.py` validates names and normalized emails from `users.csv`, cleanly separates duplicate emails from invalid rows, and reports line-by-line results.
>
> For Tasks 4 and 5, I audited my actual repositories: for complex Python, `Scholarship-Intelligence-Crawler` implements an SSRF guard blocking private and cloud-metadata CIDRs plus a deterministic 7-gate verification engine; for complex databases, `agentic-universe-assignment-a` implements an 8-table WAL SQLite ledger with partial/expression indexes, correlated SQL reconciliation, and AES-256-GCM plus HMAC blind-indexed PII."

---

### [1:45 – 3:00] Assignment 2: AI Self-Assessment, Chatbot Security & Vector DBs (~170 words)
> **[Visual: Show Mermaid diagram in `llm_chatbot_architecture.md` and comparison table in `vector_databases.md`]**
>
> "In Assignment 2, I started with an honest self-assessment grounded in my actual repositories: `A` in LLM application and API integration, `B` in applied AI workflows and Machine Learning clustering/evaluation, and `C` in Deep Learning, since my public repos focus on API orchestration and architecture rather than custom PyTorch model training.
>
> For the LLM Chatbot architecture, I mapped all 12 layers from React SSE streaming and FastAPI orchestration through JWT/RBAC auth, token-budgeted context management, RAG retrieval, and redacted observability. Critically for AccuKnox, I analyzed 9 AI security risks—especially indirect prompt injection via retrieved documents, cross-tenant vector leakage, insecure Markdown/XSS output handling, excessive tool agency, and secret management—pairing each with concrete backend controls.
>
> For Vector Databases, I explained embeddings, cosine vs. Euclidean distance, HNSW graphs, and metadata filtering, then compared FAISS, ChromaDB, Pinecone, Weaviate, Qdrant, and pgvector. For a 2.5-million-chunk enterprise security chatbot requiring strict VPC data residency and RBAC ACLs, I recommended self-hosted Qdrant for its single-stage payload-filtered HNSW and SQ8 quantization, while noting `pgvector` as the cleaner choice at smaller scales tied closely to Postgres."

---

### [3:00 – 3:45] Assignment 3: Project I Am Proud Of — Interview Accelerator (~105 words)
> **[Visual: Show `Interview-Accelerator` architecture diagram & `backend/core/security.py`]**
>
> "For Assignment 3, among my accessible projects, I selected **Interview Accelerator**—my live full-stack FastAPI, React, TypeScript, and SQLite platform. Candidates upload PDF or DOCX resumes and job descriptions, receive a deterministic 5-dimension Job Fit score, complete a 3-level adaptive voice or text interview, and get a 7-competency report.
>
> The hardest challenge was keeping evaluation deterministic and safe on untrusted inputs: `DemoProvider` acts as an automatic offline fallback if external Gemini, OpenAI, or Groq calls fail, while `security.py` sanitizes filenames, enforces upload limits, strips control characters, and flags injection patterns. Looking at it with a security engineer's eye, I also documented what still needs hardening—like tightening CORS, adding JWT session ownership, and replacing regex-only injection checks."

---

### [3:45 – 4:00] Conclusion (~35 words)
> **[Visual: Final slide with `pytest` summary and repo URL]**
>
> "Everything—source code, 14 passing tests, execution logs, diagrams, and documentation—is cleanly organized and reproducible in this repository. Thank you for your time, and I look forward to discussing the technical and security details in our interview."
