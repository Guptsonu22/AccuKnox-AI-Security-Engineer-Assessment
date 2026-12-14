# Execution & Verification Evidence

All tests and CLI scripts below were executed inside the project's isolated Python 3.14 `.venv` (`requests`, `matplotlib`, `pytest`) after formatting and final code edits.

---

## 1. Automated Test Suite (`pytest`)

**Command:**
```powershell
.\.venv\Scripts\python.exe -m pytest assignment-1\tests -v
```

**Verified Output (`14 passed in 4.73s`):**
```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\Sonu\OneDrive\Desktop\AccuKnox\AccuKnox-AI-Security-Engineer-Assessment\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Sonu\OneDrive\Desktop\AccuKnox
collecting ... collected 14 items

AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_api_to_sqlite.py::test_parse_book_item_valid_and_missing_fields PASSED [  7%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_api_to_sqlite.py::test_store_books_deduplication_and_sql_injection_safety PASSED [ 14%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_api_to_sqlite.py::test_fetch_books_from_local_http_server_and_cli PASSED [ 21%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_api_to_sqlite.py::test_fetch_books_handles_http_error_and_invalid_json PASSED [ 28%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_api_to_sqlite.py::test_store_books_rolls_back_on_db_error PASSED [ 35%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_csv_to_sqlite.py::test_validate_name_and_email PASSED [ 42%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_csv_to_sqlite.py::test_import_sample_users_csv_and_idempotent_rerun PASSED [ 50%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_csv_to_sqlite.py::test_sql_injection_payload_stored_safely PASSED [ 57%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_csv_to_sqlite.py::test_missing_file_and_invalid_headers PASSED [ 64%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_student_scores.py::test_parse_validate_and_statistics_with_ties PASSED [ 71%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_student_scores.py::test_empty_dataset_and_invalid_inputs PASSED [ 78%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_student_scores.py::test_live_http_api_and_png_generation PASSED [ 85%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_student_scores.py::test_api_error_strict_vs_fallback PASSED [ 92%]
AccuKnox-AI-Security-Engineer-Assessment/assignment-1/tests/test_student_scores.py::test_generate_bar_chart_direct PASSED [100%]

============================= 14 passed in 4.73s ==============================
```

---

## 2. Task 1: Live Open Library API Ingestion & Deduplication (`api_to_sqlite.py`)

**Command:**
```powershell
.\.venv\Scripts\python.exe assignment-1\api_to_sqlite.py --query "computer security" --limit 10
```

**Run 1 (Fresh Database):**
```text
=== Book Ingestion Summary ===
API Endpoint      : https://openlibrary.org/search.json
Search Query      : computer security
Database Path     : C:\Users\Sonu\OneDrive\Desktop\AccuKnox\AccuKnox-AI-Security-Engineer-Assessment\assignment-1\database\books.db
Records Fetched   : 10
Valid Records     : 10
Inserted          : 10
Duplicates Skipped: 0
Invalid Skipped   : 0

=== Stored Books (10 total) ===
ID   | Year   | Title                                  | Author(s)                        | External ID
------------------------------------------------------------------------------------------------------------
3    | 1991   | Computer Security Basics               | Deborah Russell, Sr. G.T Gang... | /works/OL3701088W
8    | 1994   | Fundamentals of Computer Security T... | Edward G. Amoroso                | /works/OL2299599W
2    | 1999   | Computer security                      | Dieter Gollmann                  | /works/OL1972543W
5    | 2002   | Computer Security                      | Matt Bishop                      | /works/OL8020217W
9    | 2004   | Principles of computer security        | Wm. Arthur Conklin               | /works/OL15111427W
1    | 2007   | Computer security                      | William Stallings                | /works/OL1864988W
4    | 2011   | Introduction to computer security      | Michael T. Goodrich              | /works/OL15455592W
6    | 2016   | Cloud Computing Security               | John R. Vacca                    | /works/OL21695140W
10   | 2016   | Hacking                                | John Slavio                      | /works/OL29648897W
7    | 2017   | Computer Security                      | Wenliang Du                      | /works/OL26437652W
```

**Run 2 (Idempotent Re-Run — Duplicates Skipped):**
```text
=== Book Ingestion Summary ===
API Endpoint      : https://openlibrary.org/search.json
Search Query      : computer security
Database Path     : C:\Users\Sonu\OneDrive\Desktop\AccuKnox\AccuKnox-AI-Security-Engineer-Assessment\assignment-1\database\books.db
Records Fetched   : 10
Valid Records     : 10
Inserted          : 0
Duplicates Skipped: 10
Invalid Skipped   : 0
```

---

## 3. Task 2: Student Scores Analytics & Matplotlib Bar Chart (`student_scores.py`)

**Command:**
```powershell
.\.venv\Scripts\python.exe assignment-1\student_scores.py
```

**Verified Output:**
```text
=== Student Scores Report ===
Data Source    : reproducible_sample (student_scores.json)
Assessment     : Python & AI Security Fundamentals Quiz
Total Students : 7
Average Score  : 83.07
Highest Score  : 94.00 (Diya Nair)
Lowest Score   : 68.00 (Rohan Kapoor)
Chart Saved To : C:\Users\Sonu\OneDrive\Desktop\AccuKnox\AccuKnox-AI-Security-Engineer-Assessment\assignment-1\outputs\student_scores.png

Individual Student Scores:
  - [STU-101] Aarav Mehta: 88.50
  - [STU-102] Diya Nair: 94.00
  - [STU-103] Kabir Joshi: 76.00
  - [STU-104] Meera Iyer: 91.50
  - [STU-105] Rohan Kapoor: 68.00
  - [STU-106] Sneha Kulkarni: 84.00
  - [STU-107] Vikram Rao: 79.50
```

*(Live HTTP API retrieval via `requests.get()` is additionally tested end-to-end in `test_live_http_api_and_png_generation` using an ephemeral local `ThreadingHTTPServer`.)*

**Generated Visualization:**  
![Student Test Scores Bar Chart](../assignment-1/outputs/student_scores.png)

---

## 4. Task 3: CSV Validation & SQLite Import (`csv_to_sqlite.py`)

**Command:**
```powershell
.\.venv\Scripts\python.exe assignment-1\csv_to_sqlite.py
```

**Run 1 (Fresh Database):**
```text
=== CSV to SQLite Import Summary ===
CSV File          : C:\Users\Sonu\OneDrive\Desktop\AccuKnox\AccuKnox-AI-Security-Engineer-Assessment\assignment-1\sample_data\users.csv
Database Path     : C:\Users\Sonu\OneDrive\Desktop\AccuKnox\AccuKnox-AI-Security-Engineer-Assessment\assignment-1\database\users.db
Total Data Rows   : 11
Inserted (Valid)  : 5
Duplicates Skipped: 2
Invalid Rejected  : 4

Successful Records:
  - Row 2: Alice Johnson <alice.johnson@example.com>
  - Row 3: Bob Smith <bob.smith@example.org>
  - Row 4: Priya Sharma <priya.sharma@example.net>
  - Row 5: Rohan Verma <rohan.verma@example.com>
  - Row 12: Ananya Das <ananya.das@example.edu>

Failed / Skipped Records:
  - Row 6 [DUPLICATE]: Duplicate email 'alice.johnson@example.com' already exists. (name='Alice Duplicate', email='alice.johnson@example.com')
  - Row 7 [DUPLICATE]: Duplicate email 'bob.smith@example.org' already exists. (name='Bob Twin', email='bob.smith@example.org')
  - Row 8 [INVALID]: Name is empty. (name='', email='missing.name@example.com')
  - Row 9 [INVALID]: Email is empty. (name='No Email User', email='')
  - Row 10 [INVALID]: Email 'not-an-email' has invalid local/domain structure. (name='Bad Email Format', email='not-an-email')
  - Row 11 [INVALID]: Email 'user@example..com' contains consecutive dots. (name='Invalid Double Dot', email='user@example..com')

Total Users Currently in Database: 5
```

**Run 2 (Idempotent Re-Run — Existing Emails Skipped):**
```text
Total Data Rows   : 11
Inserted (Valid)  : 0
Duplicates Skipped: 7
Invalid Rejected  : 4
Total Users Currently in Database: 5
```
