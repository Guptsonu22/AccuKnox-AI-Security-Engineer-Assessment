"""Automated tests for Task 3: csv_to_sqlite.py."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ASSIGNMENT_DIR = Path(__file__).resolve().parents[1]
if str(ASSIGNMENT_DIR) not in sys.path:
    sys.path.insert(0, str(ASSIGNMENT_DIR))

from csv_to_sqlite import (  # noqa: E402
    CsvImportError,
    fetch_stored_users,
    import_users_from_csv,
    main,
    validate_email,
    validate_name,
)


def test_validate_name_and_email() -> None:
    assert validate_name("  Alice   Johnson ") == ("Alice Johnson", None)
    assert validate_name("   ")[0] is None
    assert validate_name("Bad\x00Name")[0] is None

    assert validate_email("  Alice.Smith@EXAMPLE.COM ") == (
        "alice.smith@example.com",
        None,
    )
    assert validate_email("not-an-email")[0] is None
    assert validate_email("bad..dots@example.com")[0] is None
    assert validate_email("missing-tld@localhost")[0] is None


def test_import_sample_users_csv_and_idempotent_rerun(tmp_path: Path) -> None:
    sample_csv = ASSIGNMENT_DIR / "sample_data" / "users.csv"
    db_path = tmp_path / "users.db"

    first_report = import_users_from_csv(csv_path=sample_csv, db_path=db_path)
    assert first_report.total_rows == 11
    assert first_report.inserted_count == 5
    assert first_report.duplicate_count == 2
    assert first_report.invalid_count == 4

    stored = fetch_stored_users(db_path)
    assert len(stored) == 5
    emails = {row["email"] for row in stored}
    assert emails == {
        "alice.johnson@example.com",
        "bob.smith@example.org",
        "priya.sharma@example.net",
        "rohan.verma@example.com",
        "ananya.das@example.edu",
    }

    # Re-running the same CSV against the same DB skips all 5 as duplicates
    second_report = import_users_from_csv(csv_path=sample_csv, db_path=db_path)
    assert second_report.inserted_count == 0
    assert second_report.duplicate_count == 7
    assert second_report.invalid_count == 4
    assert len(fetch_stored_users(db_path)) == 5


def test_sql_injection_payload_stored_safely(tmp_path: Path) -> None:
    csv_file = tmp_path / "sqli.csv"
    csv_file.write_text(
        'name,email\n"Bobby\'; DROP TABLE users;--",bobby.tables@example.com\n',
        encoding="utf-8",
    )
    db_path = tmp_path / "sqli.db"
    exit_code = main(["--csv-path", str(csv_file), "--db-path", str(db_path)])
    assert exit_code == 0

    stored = fetch_stored_users(db_path)
    assert len(stored) == 1
    assert stored[0]["name"] == "Bobby'; DROP TABLE users;--"
    assert stored[0]["email"] == "bobby.tables@example.com"


def test_missing_file_and_invalid_headers(tmp_path: Path) -> None:
    with pytest.raises(CsvImportError, match="not found"):
        import_users_from_csv(tmp_path / "missing.csv", tmp_path / "db.sqlite")

    bad_headers = tmp_path / "bad_headers.csv"
    bad_headers.write_text("full_name,phone\nAlice,12345\n", encoding="utf-8")
    with pytest.raises(CsvImportError, match="must contain 'name' and 'email'"):
        import_users_from_csv(bad_headers, tmp_path / "db.sqlite")
