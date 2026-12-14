# Assignment 1 — Task 5: Most Complex Database Implementation

## 1. Evaluation Across Inspected Repositories

I inspected the database schemas, queries, migrations, and data-access layers across your repositories:

| Repository | Engine / Stack | Genuine Database Strengths Observed | Assessment |
| :--- | :--- | :--- | :--- |
| **[`agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a)** | Raw `sqlite3` (WAL mode) | 8 normalized tables, composite PKs, `CHECK` & `UNIQUE` constraints, partial & expression indexes, `BEGIN IMMEDIATE` transactions, multi-pass correlated SQL `UPDATE ... WHERE EXISTS`, `LEFT JOIN` analytics, `ON CONFLICT DO UPDATE`, AES-GCM + HMAC blind-indexed PII | **Strongest Genuine Database Engineering** |
| [`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler) | SQLAlchemy ORM + SQLite | 11 relational models (`CandidateURL`, `CrawlRun`, `CrawlAttempt`, `Scholarship`, `FieldEvidence`, `VerificationRecord`, `ScholarshipChangeHistory`), cascading deletes, append-only audit logs (`is_latest`, `is_current`) | Strong Runner-Up (ORM Modeling & Audit Provenance) |
| [`Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator) | Raw `sqlite3` DAOs (WAL mode) | 7 normalized tables with `ON DELETE CASCADE`, parameterized SQLite DAOs, context-managed commit/rollback | Clean Transactional Application DB |
| [`veidalabs-backend-assignment`](https://github.com/Guptsonu22/veidalabs-backend-assignment) | PostgreSQL / Supabase (`supabase/schema.sql`) | `UUID` keys, `CHECK` constraints, **Row-Level Security (RLS)** policies (`auth.uid() = id`) | Notable PostgreSQL Security Pattern (small 3-table schema) |
| [`EventEase`](https://github.com/Guptsonu22/EventEase) / [`booking-platform-api`](https://github.com/Guptsonu22/booking-platform-api) | PostgreSQL + Prisma ORM | Relational Prisma schemas, unique composite slot constraints, SQL init migrations | Standard CRUD Web App Schemas |
| [`hrone-attendance-api`](https://github.com/Guptsonu22/hrone-attendance-api) | MongoDB (`pymongo`) | Atomic `find_one_and_update`, concurrency race-condition testing, embedded audit `history` array | Strongest NoSQL Implementation |

---

## 2. Recommended Repository & Exact Files

- **Repository:** [`https://github.com/Guptsonu22/agentic-universe-assignment-a`](https://github.com/Guptsonu22/agentic-universe-assignment-a)
- **Primary Database Files:**
  - [`solution/db/schema.py`](https://github.com/Guptsonu22/agentic-universe-assignment-a/blob/main/solution/db/schema.py) — DDL for 8 normalized tables and 8 performance indexes.
  - [`solution/db/connection.py`](https://github.com/Guptsonu22/agentic-universe-assignment-a/blob/main/solution/db/connection.py) — Connection lifecycle, SQLite pragmas, and `BEGIN IMMEDIATE` transaction manager.
  - [`solution/ingestion/lead_ingestor.py`](https://github.com/Guptsonu22/agentic-universe-assignment-a/blob/main/solution/ingestion/lead_ingestor.py) — Parameterized upsert/merge logic and `ON CONFLICT DO UPDATE` metric counters.
  - [`solution/ingestion/reconciler.py`](https://github.com/Guptsonu22/agentic-universe-assignment-a/blob/main/solution/ingestion/reconciler.py) — Two-stage orphan reconciliation using correlated `UPDATE ... WHERE EXISTS`.
  - [`solution/reporting/call_facts.py`](https://github.com/Guptsonu22/agentic-universe-assignment-a/blob/main/solution/reporting/call_facts.py) — `LEFT JOIN` analytical query driving downstream reports.

---

## 3. Detailed Database Engineering Evaluation

### A. Database Schema & Normalization (8 Tables)
Defined idempotently in `SCHEMA_DDL` inside `solution/db/schema.py`:
1. `workflows`: Reference workflow metadata (`workflow_id` PK).
2. `disposition_catalogue`: Valid call dispositions per workflow with **composite primary key** `PRIMARY KEY (workflow_id, code)` and boolean domain checks.
3. `ingestion_runs`: Drop-level tracking (`drop_id` PK, constrained `status`).
4. `ingested_files`: File-level idempotency registry storing `file_path`, `file_type`, `file_hash` (`CHAR(64)` SHA-256), and `record_count`.
5. `leads`: Master deduplicated customer leads with **blind-indexed PII** (`phone_blind_index CHAR(64)`), display-safe `phone_masked`, AES-256-GCM encrypted `phone_encrypted` and `customer_name_encrypted`, and `UNIQUE (workflow_id, phone_blind_index)`.
6. `lead_rejections`: Zero-PII quarantine/rejection log with `UNIQUE (workflow_id, batch_id, row_number)`.
7. `interaction_ledger`: Append-only call event store (`event_id` PK) holding dual timestamps (`occurred_at_utc`, `occurred_at_ist`), optional `lead_id` FK, and `is_orphan` reconciliation flag.
8. `quality_metrics`: Cumulative operational metrics keyed by `PRIMARY KEY (scope, metric_key)`.

```mermaid
erDiagram
    workflows ||--o{ disposition_catalogue : "has codes"
    workflows ||--o{ leads : "scopes"
    workflows ||--o{ lead_rejections : "tracks"
    workflows ||--o{ interaction_ledger : "categorizes"
    ingestion_runs ||--o{ ingested_files : "contains"
    ingestion_runs ||--o{ lead_rejections : "records"
    ingestion_runs ||--o{ interaction_ledger : "ingests"
    leads ||--o{ interaction_ledger : "links to (nullable until reconciled)"
```

### B. Relationships & Constraints
- **Foreign Keys Enforced at Runtime:** `PRAGMA foreign_keys = ON;` is applied on every connection in `DatabaseManager.create_connection()`, enforcing referential integrity across `workflows`, `ingestion_runs`, and `leads`.
- **Domain & Uniqueness Constraints:**
  - `CHECK (status IN ('IN_PROGRESS', 'COMPLETED', 'FAILED'))`
  - `CHECK (file_type IN ('lead_csv', 'event_jsonl'))`
  - `CHECK (is_terminal IN (0, 1))`, `CHECK (is_success IN (0, 1))`, `CHECK (is_orphan IN (0, 1))`
  - `UNIQUE (workflow_id, phone_blind_index)` ensures a phone number cannot be duplicated within the same workflow even when stored encrypted.

### C. SQL Queries, Joins & Upserts
- **Parameterized SQL Throughout:** All reads and writes across `lead_ingestor.py`, `event_ingestor.py`, `reconciler.py`, and `call_facts.py` bind values via `?` placeholders—zero string interpolation of user/CSV values.
- **Relational `LEFT JOIN` Analytics (`call_facts.py`):** Joins `interaction_ledger il` against `disposition_catalogue dc` on `(il.workflow_id = dc.workflow_id AND il.disposition_code = dc.code)` filtered to reconciled rows (`WHERE il.is_orphan = 0 AND il.lead_id IS NOT NULL ORDER BY il.call_id, il.occurred_at_utc ASC`).
- **Two-Pass Correlated SQL Reconciliation (`reconciler.py`):**
  1. Links orphan events with `phone_blind_index` to matching `leads` via `EXISTS` + scalar subquery.
  2. Links orphan `disposition.override` events (which lack phone numbers) to `lead_id` via sibling `interaction_ledger` events sharing the same `call_id`.
- **Atomic Counter Upsert (`lead_ingestor.py`):** Uses SQLite's `INSERT INTO quality_metrics ... ON CONFLICT (scope, metric_key) DO UPDATE SET metric_value = quality_metrics.metric_value + excluded.metric_value`.

### D. Indexes & Query Optimization
`schema.py` defines **8 targeted indexes** aligned directly with downstream access patterns:
- `idx_leads_report_order (workflow_id, external_ref)` — eliminates filesort for `lead_report.csv`.
- `idx_leads_batch_grouping (workflow_id, batch_id)` — accelerates `GROUP BY` batch summaries.
- `idx_ledger_call_events (is_orphan, call_id, occurred_at_utc)` — covering sort order for `call_facts.py`.
- **Partial Index:** `CREATE INDEX idx_ledger_orphan_matching ON interaction_ledger (workflow_id, phone_blind_index) WHERE is_orphan = 1;` — shrinks index footprint to only unresolved events during reconciliation.
- **Expression Index:** `CREATE INDEX idx_ledger_ist_date ON interaction_ledger (workflow_id, date(occurred_at_ist), event_type);` — accelerates date-grouped IST queries.

### E. Transactions & Data Integrity
- **WAL & Write-Lock Safety (`connection.py`):** Configures `PRAGMA journal_mode = WAL;`, `PRAGMA synchronous = NORMAL;`, and `PRAGMA busy_timeout = 5000;` to reduce lock contention.
- **Explicit `BEGIN IMMEDIATE` Transactions:** `DatabaseManager.transaction()` acquires an immediate write lock at transaction start and guarantees `commit()` on success or `rollback()` on exception inside a `try/except/finally` context manager.
- **File-Level Idempotency & Cryptographic Integrity:** Checks SHA-256 `file_hash` in `ingested_files` to skip duplicate re-ingestion safely, while encrypting PII (`phone_encrypted`, `customer_name_encrypted`) with AES-256-GCM and indexing via keyed HMAC-SHA256 (`phone_blind_index`) so the database supports exact lookups without exposing raw PII.

---

## 4. Honest Scope & Limitations Assessment

- **What Is Evidenced:** Very strong single-node relational schema design, SQLite concurrency/pragma tuning, partial/expression indexing, transactional ingestion, SQL reconciliation, and cryptographic PII storage in Python.
- **What Is Not Evidenced in Inspected Repos:** While `veidalabs-backend-assignment` shows PostgreSQL RLS DDL and `EventEase`/`booking-platform-api` use Prisma with PostgreSQL, none of the inspected repositories demonstrate high-scale distributed PostgreSQL administration (e.g., table partitioning, `pg_stat_statements` tuning, read replicas, or Alembic multi-branch PostgreSQL migrations). Framing `agentic-universe-assignment-a` accurately as strong **SQLite relational & security-first data engineering** is honest and defensible in interviews.
