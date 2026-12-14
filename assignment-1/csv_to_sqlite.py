"""Task 3: Import and validate user records from CSV into SQLite with deduplication.

Usage:
    python csv_to_sqlite.py
    python csv_to_sqlite.py --csv-path sample_data/users.csv --db-path database/users.db
"""

from __future__ import annotations

import argparse
import csv
import logging
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV_PATH = BASE_DIR / "sample_data" / "users.csv"
DEFAULT_DB_PATH = BASE_DIR / "database" / "users.db"

# Strict pragmatic RFC-aligned email pattern (rejects whitespace, missing TLD, etc.)
EMAIL_REGEX = re.compile(r"^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+$")
MAX_NAME_LENGTH = 120
MAX_EMAIL_LENGTH = 254

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


class CsvImportError(Exception):
    """Raised when the CSV file is missing, unreadable, or lacks required headers."""


@dataclass(frozen=True)
class ValidUser:
    """Validated user record ready for insertion."""

    row_number: int
    name: str
    email: str


@dataclass(frozen=True)
class FailedRow:
    """Record describing why a CSV row was rejected or skipped."""

    row_number: int
    raw_name: str
    raw_email: str
    category: str  # "duplicate" or "invalid"
    reason: str


@dataclass
class ImportReport:
    """Structured summary of the CSV-to-SQLite import operation."""

    total_rows: int = 0
    inserted_count: int = 0
    duplicate_count: int = 0
    invalid_count: int = 0
    inserted_users: list[ValidUser] = field(default_factory=list)
    failed_rows: list[FailedRow] = field(default_factory=list)


def validate_name(raw_name: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """Validate and normalize a user's display name."""
    if raw_name is None:
        return None, "Name is missing."
    cleaned = " ".join(raw_name.strip().split())
    if not cleaned:
        return None, "Name is empty."
    if len(cleaned) > MAX_NAME_LENGTH:
        return None, f"Name exceeds maximum length ({MAX_NAME_LENGTH} chars)."
    if any(ord(ch) < 32 for ch in cleaned):
        return None, "Name contains illegal control characters."
    return cleaned, None


def validate_email(raw_email: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """Validate and normalize an email address to lowercase."""
    if raw_email is None:
        return None, "Email is missing."
    cleaned = raw_email.strip().lower()
    if not cleaned:
        return None, "Email is empty."
    if len(cleaned) > MAX_EMAIL_LENGTH:
        return None, f"Email exceeds maximum length ({MAX_EMAIL_LENGTH} chars)."
    if ".." in cleaned:
        return None, f"Email '{cleaned}' contains consecutive dots."
    local_part, _, domain_part = cleaned.partition("@")
    if not local_part or not domain_part or len(local_part) > 64:
        return None, f"Email '{cleaned}' has invalid local/domain structure."
    if not EMAIL_REGEX.match(cleaned):
        return None, f"Email '{cleaned}' failed format validation."
    return cleaned, None


def init_users_db(conn: sqlite3.Connection) -> None:
    """Create the users table with UNIQUE constraint on normalized email."""
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        );
        """
    )


def import_users_from_csv(csv_path: Path, db_path: Path) -> ImportReport:
    """Read, validate, deduplicate, and insert CSV user records into SQLite.

    Uses parameterized SQL and a single database transaction with ON CONFLICT DO NOTHING
    to enforce uniqueness at the database layer without aborting valid rows.
    """
    if not csv_path.exists() or not csv_path.is_file():
        raise CsvImportError(f"CSV file not found: {csv_path}")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    report = ImportReport()
    now_iso = datetime.now(timezone.utc).isoformat()

    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise CsvImportError("CSV file is empty or missing a header row.")

            normalized_headers = {
                header.strip().lower(): header
                for header in reader.fieldnames
                if header is not None
            }
            if "name" not in normalized_headers or "email" not in normalized_headers:
                raise CsvImportError(
                    f"CSV must contain 'name' and 'email' columns. Found: {reader.fieldnames}"
                )

            name_col = normalized_headers["name"]
            email_col = normalized_headers["email"]

            conn = sqlite3.connect(str(db_path))
            try:
                conn.row_factory = sqlite3.Row
                with conn:
                    init_users_db(conn)

                    for row_num, row in enumerate(reader, start=2):
                        # Skip completely blank lines safely
                        if not row or all(
                            (v is None or not str(v).strip()) for v in row.values()
                        ):
                            continue

                        report.total_rows += 1
                        raw_name = row.get(name_col) or ""
                        raw_email = row.get(email_col) or ""

                        clean_name, name_err = validate_name(raw_name)
                        if name_err is not None:
                            report.invalid_count += 1
                            report.failed_rows.append(
                                FailedRow(
                                    row_number=row_num,
                                    raw_name=raw_name.strip(),
                                    raw_email=raw_email.strip(),
                                    category="invalid",
                                    reason=name_err,
                                )
                            )
                            continue

                        clean_email, email_err = validate_email(raw_email)
                        if email_err is not None:
                            report.invalid_count += 1
                            report.failed_rows.append(
                                FailedRow(
                                    row_number=row_num,
                                    raw_name=clean_name or "",
                                    raw_email=raw_email.strip(),
                                    category="invalid",
                                    reason=email_err,
                                )
                            )
                            continue

                        assert clean_name is not None and clean_email is not None
                        cursor = conn.execute(
                            """
                            INSERT INTO users (name, email, created_at)
                            VALUES (?, ?, ?)
                            ON CONFLICT(email) DO NOTHING;
                            """,
                            (clean_name, clean_email, now_iso),
                        )
                        if cursor.rowcount == 1:
                            report.inserted_count += 1
                            report.inserted_users.append(
                                ValidUser(
                                    row_number=row_num,
                                    name=clean_name,
                                    email=clean_email,
                                )
                            )
                        else:
                            report.duplicate_count += 1
                            report.failed_rows.append(
                                FailedRow(
                                    row_number=row_num,
                                    raw_name=clean_name,
                                    raw_email=clean_email,
                                    category="duplicate",
                                    reason=f"Duplicate email '{clean_email}' already exists.",
                                )
                            )
            finally:
                conn.close()
    except OSError as exc:
        raise CsvImportError(f"Failed to read CSV file '{csv_path}': {exc}") from exc

    return report


def fetch_stored_users(db_path: Path) -> list[dict[str, Any]]:
    """Return all users stored in the SQLite users table."""
    if not db_path.exists():
        return []
    conn = sqlite3.connect(str(db_path))
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, name, email, created_at FROM users ORDER BY id ASC;"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Import validated user records from a CSV file into SQLite."
    )
    parser.add_argument(
        "--csv-path",
        type=Path,
        default=DEFAULT_CSV_PATH,
        help="Path to source users.csv file.",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite database file.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entrypoint for Task 3."""
    args = build_arg_parser().parse_args(argv)
    try:
        report = import_users_from_csv(csv_path=args.csv_path, db_path=args.db_path)
    except (CsvImportError, sqlite3.Error) as exc:
        logger.error("CSV import failed: %s", exc)
        return 1

    print("\n=== CSV to SQLite Import Summary ===")
    print(f"CSV File          : {args.csv_path}")
    print(f"Database Path     : {args.db_path}")
    print(f"Total Data Rows   : {report.total_rows}")
    print(f"Inserted (Valid)  : {report.inserted_count}")
    print(f"Duplicates Skipped: {report.duplicate_count}")
    print(f"Invalid Rejected  : {report.invalid_count}")

    if report.inserted_users:
        print("\nSuccessful Records:")
        for user in report.inserted_users:
            print(f"  - Row {user.row_number}: {user.name} <{user.email}>")

    if report.failed_rows:
        print("\nFailed / Skipped Records:")
        for failed in report.failed_rows:
            print(
                f"  - Row {failed.row_number} [{failed.category.upper()}]: "
                f"{failed.reason} (name='{failed.raw_name}', email='{failed.raw_email}')"
            )

    stored = fetch_stored_users(args.db_path)
    print(f"\nTotal Users Currently in Database: {len(stored)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
