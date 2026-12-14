# Assignment 1: Python Programming & Database

This directory contains all five deliverables for **Assignment 1**: three production-grade Python CLI modules backed by automated `pytest` tests (`tests/`), plus evidence-based evaluations of your strongest genuine Python and Database repositories (`task4_complex_python.md`, `task5_complex_database.md`).

---

## Directory Contents

| File / Folder | Purpose |
| :--- | :--- |
| [`api_to_sqlite.py`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/api_to_sqlite.py) | **Task 1:** Fetches book metadata from Open Library REST API and persists deduplicated records into SQLite. |
| [`student_scores.py`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/student_scores.py) | **Task 2:** Fetches student scores from a REST API (with reproducible fallback), computes stats, and generates a Matplotlib PNG bar chart. |
| [`csv_to_sqlite.py`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/csv_to_sqlite.py) | **Task 3:** Validates `name` & `email` from `users.csv`, imports valid rows transactionally into SQLite, and reports duplicates/rejections. |
| [`task4_complex_python.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/task4_complex_python.md) | **Task 4:** Technical evaluation of your most complex genuine Python implementation (`Scholarship-Intelligence-Crawler`). |
| [`task5_complex_database.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/task5_complex_database.md) | **Task 5:** Technical evaluation of your strongest genuine database implementation (`agentic-universe-assignment-a`). |
| [`sample_data/users.csv`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/sample_data/users.csv) | Synthetic test dataset exercising valid, trimmed, case-insensitive duplicate, and malformed rows. |
| [`sample_data/student_scores.json`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/sample_data/student_scores.json) | Reproducible JSON payload for Task 2 when no live scores API URL is configured/available. |
| [`outputs/student_scores.png`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/outputs/student_scores.png) | Generated bar chart visualization from `student_scores.py`. |
| [`tests/`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests) | 14 automated `pytest` unit and HTTP-integration test cases covering Tasks 1–3. |

---

## Setup & Execution Instructions

From the repository root (`AccuKnox-AI-Security-Engineer-Assessment/`):

```powershell
# 1. Create and activate virtual environment (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install Assignment 1 dependencies
pip install -r assignment-1\requirements.txt

# 3. Run all automated tests
python -m pytest assignment-1\tests -v

# 4. Run Task 1 (live Open Library REST API -> SQLite)
python assignment-1\api_to_sqlite.py --query "computer security" --limit 10

# 5. Run Task 2 (Student scores -> statistics + Matplotlib PNG)
python assignment-1\student_scores.py
# Optional live API mode:
# python assignment-1\student_scores.py --api-url https://your-api.example.com/scores --strict-api

# 6. Run Task 3 (CSV validation & import -> SQLite)
python assignment-1\csv_to_sqlite.py --csv-path assignment-1\sample_data\users.csv
```

---

## Database Design & Security Practices

### Task 1 (`books` table in `database/books.db`)
- Columns: `id` (PK), `external_id` (`UNIQUE`), `dedup_fingerprint` (SHA-256 of normalized `title|author|year`, `UNIQUE`), `title`, `author`, `publication_year` (`CHECK (publication_year BETWEEN 1000 AND 2100)`), `source_api`, `created_at`.
- Index: `idx_books_year` on `publication_year`.
- **Two-Tier Deduplication:** Prevents duplicates both by canonical API identifier (`/works/OL...`) and by normalized metadata fingerprint via `INSERT ... ON CONFLICT DO NOTHING`.
- **API Limitation Note:** Open Library search items occasionally omit `first_publish_year` or `author_name`. Rather than inventing placeholder years, `parse_book_item()` rejects incomplete records and records exact skip reasons in `IngestionReport.skipped_details`.

### Task 3 (`users` table in `database/users.db`)
- Columns: `id` (PK), `name`, `email` (`UNIQUE`), `created_at`.
- Email addresses are normalized (`strip().lower()`) and checked against strict format constraints (max 254 chars, no consecutive dots, valid local/domain segments).
- **Parameterized SQL & Transactions:** All inserts and queries use `?` parameter binding inside `with conn:` blocks so SQL injection payloads (verified by tests) are stored safely as literal strings without altering SQL syntax.

---

## Verified Execution Summary

- **`pytest`:** 14/14 test cases passed (`test_api_to_sqlite.py`, `test_student_scores.py`, `test_csv_to_sqlite.py`), including ephemeral `ThreadingHTTPServer` tests for HTTP 200/500/invalid JSON and SQL injection resistance.
- **Task 1 Live Run:** Fetched 10 records from `https://openlibrary.org/search.json`, inserted 10 on first execution, and skipped 10 duplicates (`0` inserted) on immediate re-run.
- **Task 2 Run:** Computed average `83.07`, highest `94.00` (Diya Nair), lowest `68.00` (Rohan Kapoor) across 7 students and rendered `outputs/student_scores.png`.
- **Task 3 Run:** Processed 11 CSV rows from `sample_data/users.csv` — `5` inserted, `2` duplicates skipped, `4` invalid rows rejected with line-level diagnostics.
