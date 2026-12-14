# AccuKnox AI Security Engineer Trainee Assessment

**Candidate:** Sonu Kumar (`sonugupta411093@gmail.com`)  
**Target Role:** AI Security Engineer Trainee — AccuKnox India Private Limited  
**Education:** B.Tech Information Technology (2026 Graduate)  

---

## Repository Overview

This repository organizes all deliverables for the three technical assignments, automated `pytest` verification, evidence-backed portfolio evaluations, architecture & security guides, and interview preparation materials.

```mermaid
flowchart LR
    Root["AccuKnox-AI-Security-Engineer-Assessment"] --> A1["assignment-1/<br/>Python CLI + SQLite + Matplotlib + pytest + Tasks 4 & 5"]
    Root --> A2["assignment-2/<br/>Self-Assessment + LLM Chatbot Security + Vector DBs"]
    Root --> A3["assignment-3/<br/>Project Deep Dive: Interview Accelerator"]
    Root --> Docs["docs/<br/>Final Report, Evidence, Video Script & Interview Q&A"]
```

---

## Repository Structure

```text
AccuKnox-AI-Security-Engineer-Assessment/
├── README.md
├── .gitignore
├── requirements.txt
├── assignment-1/
│   ├── README.md
│   ├── requirements.txt
│   ├── api_to_sqlite.py
│   ├── student_scores.py
│   ├── csv_to_sqlite.py
│   ├── task4_complex_python.md
│   ├── task5_complex_database.md
│   ├── sample_data/
│   │   ├── users.csv
│   │   └── student_scores.json
│   ├── database/
│   ├── outputs/
│   │   └── student_scores.png
│   └── tests/
│       ├── test_api_to_sqlite.py
│       ├── test_student_scores.py
│       └── test_csv_to_sqlite.py
├── assignment-2/
│   ├── README.md
│   ├── llm_chatbot_architecture.md
│   ├── vector_databases.md
│   └── diagrams/
│       ├── llm_chatbot_architecture.mmd
│       └── rag_vector_pipeline.mmd
├── assignment-3/
│   └── README.md
└── docs/
    ├── FINAL_ASSESSMENT_REPORT.md
    ├── EXECUTION_EVIDENCE.md
    ├── VIDEO_PRESENTATION_SCRIPT.md
    └── INTERVIEW_QA_BANK.md
```

---

## Assignment Navigation

### Assignment 1 — Python Programming & Database
- **Docs:** [`assignment-1/README.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/README.md)
- **Task 1 (`api_to_sqlite.py`):** Fetches book metadata (`title`, `author`, `publication_year`) from Open Library REST API with strict validation, transactional SQLite writes, parameterized SQL, and two-tier deduplication (`external_id` + SHA-256 fingerprint).
- **Task 2 (`student_scores.py`):** Fetches student scores via REST API (with documented reproducible fallback), validates numeric ranges and empty datasets, computes stats, and generates [`outputs/student_scores.png`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/outputs/student_scores.png).
- **Task 3 (`csv_to_sqlite.py`):** Imports and validates `sample_data/users.csv` into SQLite using parameterized SQL and `ON CONFLICT(email) DO NOTHING`, reporting inserted, duplicate, and rejected rows.
- **Task 4 ([`task4_complex_python.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/task4_complex_python.md)):** Evaluates [`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler) (SSRF CIDR guard, thread-safe scheduler, deterministic 7-gate verification engine) plus [`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a) (`PIIEngine`).
- **Task 5 ([`task5_complex_database.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/task5_complex_database.md)):** Evaluates [`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a) (8-table WAL SQLite schema, partial/expression indexes, correlated SQL reconciliation, `LEFT JOIN` analytics, HMAC blind indexing + AES-256-GCM PII).

### Assignment 2 — AI, Machine Learning & LLM
- **Q1 Self-Assessment:** [`assignment-2/README.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-2/README.md) (`LLM: A | AI: B | ML: B | Deep Learning: C`, backed by repository evidence and diagnostic self-test questions).
- **Q2 LLM Chatbot Architecture & AI Security:** [`assignment-2/llm_chatbot_architecture.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-2/llm_chatbot_architecture.md) (12 components, Mermaid flow & sequence diagrams, 9 OWASP-aligned AI security risks & mitigations).
- **Q3 Vector Databases:** [`assignment-2/vector_databases.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-2/vector_databases.md) (vectors, embeddings, cosine/Euclidean, ANN, HNSW, metadata filtering, 6-way comparison, and VPC Qdrant recommendation for enterprise RAG).

### Assignment 3 — Project I Am Proud Of
- **Selected Project (`Interview Accelerator`):** [`assignment-3/README.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-3/README.md) (full architectural breakdown, security guard analysis, honest hardening roadmap, and 3-line difficulty summary; transparently compares `MediNova AI`, `SentinelCore`, and inaccessible `MyKad Detection & Verification Studio`).

### Final Documentation & Interview Prep
- **Export-Ready Master Report:** [`docs/FINAL_ASSESSMENT_REPORT.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/docs/FINAL_ASSESSMENT_REPORT.md)
- **Execution & Test Evidence:** [`docs/EXECUTION_EVIDENCE.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/docs/EXECUTION_EVIDENCE.md)
- **4-Minute Presentation Script:** [`docs/VIDEO_PRESENTATION_SCRIPT.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/docs/VIDEO_PRESENTATION_SCRIPT.md)
- **Technical Interview Q&A Bank:** [`docs/INTERVIEW_QA_BANK.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/docs/INTERVIEW_QA_BANK.md)

---

## Quickstart (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run automated test suite (14 tests)
python -m pytest assignment-1\tests -v

# Execute Assignment 1 CLI scripts
python assignment-1\api_to_sqlite.py --query "computer security" --limit 10
python assignment-1\student_scores.py
python assignment-1\csv_to_sqlite.py
```

---

## Security & Repository Hygiene

- No API keys, passwords, `.env` secrets, real user PII, or local `.db` database files are tracked in Git (`.gitignore` excludes `.env*`, `*.db`, `*.sqlite*`, `.venv/`, `__pycache__/`).
- All CSV/JSON sample datasets use synthetic RFC 2606 (`example.com`/`example.org`/`example.net`/`example.edu`) fixtures.
- Every SQLite write/read uses `?` parameterized queries inside explicit transaction blocks.
