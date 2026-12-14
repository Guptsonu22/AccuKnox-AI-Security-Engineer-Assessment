"""Automated tests for Task 1: api_to_sqlite.py."""

from __future__ import annotations

import json
import sqlite3
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ASSIGNMENT_DIR = Path(__file__).resolve().parents[1]
if str(ASSIGNMENT_DIR) not in sys.path:
    sys.path.insert(0, str(ASSIGNMENT_DIR))

from api_to_sqlite import (  # noqa: E402
    BookIngestionError,
    fetch_books_from_api,
    fetch_stored_books,
    format_books_table,
    main,
    parse_book_item,
    store_books,
)


def _start_test_server(
    status_code: int, body: str, content_type: str = "application/json"
):
    """Start an ephemeral local HTTP server returning a fixed response."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            encoded = body.encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def log_message(self, format, *args):  # noqa: A002
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_parse_book_item_valid_and_missing_fields() -> None:
    record, err = parse_book_item(
        {
            "key": "/works/OL1W",
            "title": "  Computer   Security  ",
            "author_name": ["William Stallings", "Lawrie Brown"],
            "first_publish_year": 2018,
        }
    )
    assert err is None
    assert record is not None
    assert record.title == "Computer Security"
    assert record.author == "William Stallings, Lawrie Brown"
    assert record.publication_year == 2018

    # Missing publication year is rejected cleanly without fabrication
    bad_rec, bad_err = parse_book_item(
        {"key": "/works/OL2W", "title": "No Year Book", "author_name": ["Alice"]}
    )
    assert bad_rec is None
    assert bad_err is not None and "publication year" in bad_err.lower()

    # Boolean year or out-of-range year is rejected
    bool_rec, _ = parse_book_item(
        {"title": "Bool Year", "author": "Bob", "publication_year": True}
    )
    assert bool_rec is None

    old_rec, _ = parse_book_item(
        {"title": "Too Old", "author": "Bob", "publication_year": 500}
    )
    assert old_rec is None


def test_store_books_deduplication_and_sql_injection_safety(tmp_path: Path) -> None:
    db_path = tmp_path / "books.db"
    raw_items = [
        {
            "key": "/works/OL100W",
            "title": "Security Engineering",
            "author_name": ["Ross Anderson"],
            "first_publish_year": 2020,
        },
        # Duplicate by same Open Library key
        {
            "key": "/works/OL100W",
            "title": "Security Engineering",
            "author_name": ["Ross Anderson"],
            "first_publish_year": 2020,
        },
        # Duplicate by normalized metadata even with a different key
        {
            "key": "/works/OL999W",
            "title": "  security   engineering ",
            "author_name": ["ross anderson"],
            "first_publish_year": 2020,
        },
        # Malicious SQL injection string inside title must be parameterized safely
        {
            "key": "/works/OL_SQLI",
            "title": "Robert'); DROP TABLE books;--",
            "author_name": ["Mallory"],
            "first_publish_year": 2021,
        },
        # Missing year should be counted as invalid
        {
            "key": "/works/OL_NOYEAR",
            "title": "Incomplete Metadata Book",
            "author_name": ["Unknown"],
        },
    ]

    report = store_books(db_path=db_path, raw_items=raw_items)
    assert report.fetched_count == 5
    assert report.valid_count == 4
    assert report.inserted_count == 2
    assert report.duplicate_count == 2
    assert report.invalid_count == 1

    stored = fetch_stored_books(db_path)
    assert len(stored) == 2
    titles = {row["title"] for row in stored}
    assert "Security Engineering" in titles
    assert "Robert'); DROP TABLE books;--" in titles
    assert "Security Engineering" in format_books_table(stored)


def test_fetch_books_from_local_http_server_and_cli(tmp_path: Path) -> None:
    payload = {
        "docs": [
            {
                "key": "/works/OL1864988W",
                "title": "Computer Security",
                "author_name": ["William Stallings"],
                "first_publish_year": 2007,
            },
            {
                "key": "/works/OL1972543W",
                "title": "Computer Security",
                "author_name": ["Dieter Gollmann"],
                "first_publish_year": 1999,
            },
        ]
    }
    server = _start_test_server(200, json.dumps(payload))
    try:
        url = f"http://127.0.0.1:{server.server_port}/search.json"
        db_path = tmp_path / "cli_books.db"
        exit_code = main(
            [
                "--api-url",
                url,
                "--query",
                "security",
                "--limit",
                "5",
                "--db-path",
                str(db_path),
            ]
        )
        assert exit_code == 0
        assert len(fetch_stored_books(db_path)) == 2
    finally:
        server.shutdown()
        server.server_close()


def test_fetch_books_handles_http_error_and_invalid_json() -> None:
    err_server = _start_test_server(500, "Internal Server Error", "text/plain")
    try:
        with pytest.raises(BookIngestionError):
            fetch_books_from_api(
                api_url=f"http://127.0.0.1:{err_server.server_port}/search.json"
            )
    finally:
        err_server.shutdown()
        err_server.server_close()

    bad_json_server = _start_test_server(200, "{not-valid-json", "application/json")
    try:
        with pytest.raises(BookIngestionError, match="invalid JSON"):
            fetch_books_from_api(
                api_url=f"http://127.0.0.1:{bad_json_server.server_port}/search.json"
            )
    finally:
        bad_json_server.shutdown()
        bad_json_server.server_close()


def test_store_books_rolls_back_on_db_error(tmp_path: Path) -> None:
    # Point db_path to a directory path to trigger sqlite3.Error safely
    bad_db_path = tmp_path / "is_a_directory"
    bad_db_path.mkdir()
    with pytest.raises(sqlite3.Error):
        store_books(
            db_path=bad_db_path,
            raw_items=[{"title": "Test", "author": "Author", "publication_year": 2020}],
        )
