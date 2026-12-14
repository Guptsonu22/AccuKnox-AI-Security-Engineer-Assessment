"""Task 1: Fetch book metadata from a REST API and store deduplicated records in SQLite.

Usage:
    python api_to_sqlite.py
    python api_to_sqlite.py --query "artificial intelligence" --limit 10
    python api_to_sqlite.py --db-path database/books.db
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import os
import sqlite3
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

DEFAULT_API_URL = "https://openlibrary.org/search.json"
DEFAULT_QUERY = "computer security"
DEFAULT_LIMIT = 10
DEFAULT_TIMEOUT_SECONDS = 15.0
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "database" / "books.db"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


class BookIngestionError(Exception):
    """Raised when fetching or storing book records fails critically."""


@dataclass(frozen=True)
class BookRecord:
    """Validated book record ready for relational persistence."""

    external_id: str
    dedup_fingerprint: str
    title: str
    author: str
    publication_year: int
    source_api: str


@dataclass
class IngestionReport:
    """Summary of API ingestion and SQLite persistence."""

    fetched_count: int = 0
    valid_count: int = 0
    inserted_count: int = 0
    duplicate_count: int = 0
    invalid_count: int = 0
    skipped_details: list[dict[str, Any]] = field(default_factory=list)


def compute_dedup_fingerprint(title: str, author: str, publication_year: int) -> str:
    """Generate a deterministic SHA-256 fingerprint for normalized book identity."""
    canonical = (
        f"{title.strip().casefold()}|{author.strip().casefold()}|{publication_year}"
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def fetch_books_from_api(
    api_url: str = DEFAULT_API_URL,
    query: str = DEFAULT_QUERY,
    limit: int = DEFAULT_LIMIT,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> list[dict[str, Any]]:
    """Fetch raw book items from the external REST API with strict error handling.

    Args:
        api_url: External REST endpoint URL.
        query: Search query parameter passed to Open Library.
        limit: Maximum number of records requested (1..50).
        timeout: HTTP timeout in seconds.

    Returns:
        List of raw book dictionaries parsed from JSON.

    Raises:
        ValueError: If parameters are invalid.
        BookIngestionError: On HTTP failure, network timeout, invalid JSON, or bad schema.
    """
    if not api_url or not api_url.startswith(("http://", "https://")):
        raise ValueError("api_url must be a valid HTTP/HTTPS URL.")
    if not query or not query.strip():
        raise ValueError("query must be a non-empty string.")
    if not (1 <= limit <= 50):
        raise ValueError("limit must be between 1 and 50.")

    params = {
        "q": query.strip(),
        "limit": limit,
        "fields": "key,title,author_name,first_publish_year",
    }

    try:
        response = requests.get(
            api_url,
            params=params,
            headers={
                "Accept": "application/json",
                "User-Agent": "AccuKnox-Assessment/1.0",
            },
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.Timeout as exc:
        raise BookIngestionError(
            f"API request timed out after {timeout}s: {exc}"
        ) from exc
    except requests.RequestException as exc:
        raise BookIngestionError(f"API request failed: {exc}") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise BookIngestionError(f"API returned invalid JSON: {exc}") from exc

    if isinstance(payload, dict) and isinstance(payload.get("docs"), list):
        return payload["docs"]
    if isinstance(payload, dict) and isinstance(payload.get("books"), list):
        return payload["books"]
    if isinstance(payload, list):
        return payload

    raise BookIngestionError(
        "Unexpected JSON payload structure: expected a list or object with 'docs'/'books'."
    )


def parse_book_item(
    raw_item: Any,
    source_api: str = DEFAULT_API_URL,
    max_year: Optional[int] = None,
) -> tuple[Optional[BookRecord], Optional[str]]:
    """Validate and normalize a single raw book JSON object.

    Returns:
        Tuple of (BookRecord, None) if valid, or (None, rejection_reason) if invalid.
    """
    if not isinstance(raw_item, dict):
        return None, "Record is not a JSON object."

    raw_title = raw_item.get("title")
    if not isinstance(raw_title, str) or not raw_title.strip():
        return None, "Missing or invalid 'title'."
    title = " ".join(raw_title.split())

    # Support Open Library's 'author_name' (list[str]) or generic 'author' (str)
    author: Optional[str] = None
    raw_authors = raw_item.get("author_name")
    if isinstance(raw_authors, list):
        clean_authors = [
            " ".join(a.split()) for a in raw_authors if isinstance(a, str) and a.strip()
        ]
        if clean_authors:
            author = ", ".join(clean_authors)
    elif isinstance(raw_item.get("author"), str) and raw_item["author"].strip():
        author = " ".join(raw_item["author"].split())

    if not author:
        return None, f"Book '{title}' is missing author information."

    # Support Open Library's 'first_publish_year' or generic 'publication_year'
    raw_year = raw_item.get("first_publish_year")
    if raw_year is None:
        raw_year = raw_item.get("publication_year")

    if raw_year is None or isinstance(raw_year, bool):
        return None, f"Book '{title}' is missing publication year."

    try:
        publication_year = int(raw_year)
    except (TypeError, ValueError):
        return None, f"Book '{title}' has non-integer publication year '{raw_year}'."

    upper_year = (
        max_year if max_year is not None else datetime.now(timezone.utc).year + 1
    )
    if not (1000 <= publication_year <= upper_year):
        return (
            None,
            f"Book '{title}' has out-of-range publication year {publication_year} (expected 1000..{upper_year}).",
        )

    fingerprint = compute_dedup_fingerprint(title, author, publication_year)
    raw_key = raw_item.get("key") or raw_item.get("id")
    external_id = (
        str(raw_key).strip()
        if isinstance(raw_key, str) and raw_key.strip()
        else f"fp:{fingerprint}"
    )

    return (
        BookRecord(
            external_id=external_id,
            dedup_fingerprint=fingerprint,
            title=title,
            author=author,
            publication_year=publication_year,
            source_api=source_api,
        ),
        None,
    )


def init_books_db(conn: sqlite3.Connection) -> None:
    """Create the books table and indexes idempotently."""
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            external_id TEXT NOT NULL UNIQUE,
            dedup_fingerprint TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER NOT NULL CHECK (publication_year BETWEEN 1000 AND 2100),
            source_api TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_books_year ON books (publication_year);"
    )


def store_books(
    db_path: Path,
    raw_items: list[dict[str, Any]],
    source_api: str = DEFAULT_API_URL,
) -> IngestionReport:
    """Validate raw API items and insert deduplicated books inside a SQLite transaction."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    report = IngestionReport(fetched_count=len(raw_items))
    valid_records: list[BookRecord] = []

    for index, item in enumerate(raw_items, start=1):
        record, err = parse_book_item(item, source_api=source_api)
        if record is None:
            report.invalid_count += 1
            report.skipped_details.append({"item_index": index, "reason": err})
            continue
        valid_records.append(record)

    report.valid_count = len(valid_records)
    now_iso = datetime.now(timezone.utc).isoformat()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.row_factory = sqlite3.Row
        with conn:
            init_books_db(conn)
            for book in valid_records:
                # Two-tier deduplication: external_id OR normalized (title, author, year) fingerprint.
                cursor = conn.execute(
                    """
                    INSERT INTO books (
                        external_id,
                        dedup_fingerprint,
                        title,
                        author,
                        publication_year,
                        source_api,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT DO NOTHING;
                    """,
                    (
                        book.external_id,
                        book.dedup_fingerprint,
                        book.title,
                        book.author,
                        book.publication_year,
                        book.source_api,
                        now_iso,
                    ),
                )
                if cursor.rowcount == 1:
                    report.inserted_count += 1
                else:
                    report.duplicate_count += 1
    finally:
        conn.close()

    return report


def fetch_stored_books(db_path: Path) -> list[dict[str, Any]]:
    """Query all stored books ordered by publication year and title."""
    if not db_path.exists():
        return []

    conn = sqlite3.connect(str(db_path))
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, external_id, title, author, publication_year, source_api, created_at
            FROM books
            ORDER BY publication_year ASC, title ASC;
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def format_books_table(books: list[dict[str, Any]]) -> str:
    """Format stored book records as a readable fixed-width console table."""
    if not books:
        return "No book records stored in database."

    lines = [
        f"{'ID':<4} | {'Year':<6} | {'Title':<38} | {'Author(s)':<32} | {'External ID'}",
        "-" * 108,
    ]
    for book in books:
        title = book["title"][:35] + "..." if len(book["title"]) > 38 else book["title"]
        author = (
            book["author"][:29] + "..." if len(book["author"]) > 32 else book["author"]
        )
        lines.append(
            f"{book['id']:<4} | {book['publication_year']:<6} | {title:<38} | {author:<32} | {book['external_id']}"
        )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Fetch book metadata from a REST API and store deduplicated records in SQLite."
    )
    parser.add_argument(
        "--api-url",
        default=os.getenv("BOOKS_API_URL", DEFAULT_API_URL),
        help="REST API endpoint URL (default: Open Library search API).",
    )
    parser.add_argument(
        "--query",
        default=os.getenv("BOOKS_API_QUERY", DEFAULT_QUERY),
        help="Book search query string.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help="Maximum number of books to fetch from the API (1..50).",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to local SQLite database file.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entrypoint for Task 1."""
    args = build_arg_parser().parse_args(argv)
    try:
        raw_items = fetch_books_from_api(
            api_url=args.api_url,
            query=args.query,
            limit=args.limit,
        )
        report = store_books(
            db_path=args.db_path, raw_items=raw_items, source_api=args.api_url
        )
    except (ValueError, BookIngestionError, sqlite3.Error) as exc:
        logger.error("Execution failed: %s", exc)
        return 1

    print("\n=== Book Ingestion Summary ===")
    print(f"API Endpoint      : {args.api_url}")
    print(f"Search Query      : {args.query}")
    print(f"Database Path     : {args.db_path}")
    print(f"Records Fetched   : {report.fetched_count}")
    print(f"Valid Records     : {report.valid_count}")
    print(f"Inserted          : {report.inserted_count}")
    print(f"Duplicates Skipped: {report.duplicate_count}")
    print(f"Invalid Skipped   : {report.invalid_count}")

    if report.skipped_details:
        print("\nSkipped / Invalid Details:")
        for item in report.skipped_details:
            print(f"  - Item #{item['item_index']}: {item['reason']}")

    stored = fetch_stored_books(args.db_path)
    print(f"\n=== Stored Books ({len(stored)} total) ===")
    print(format_books_table(stored))
    return 0


if __name__ == "__main__":
    sys.exit(main())
