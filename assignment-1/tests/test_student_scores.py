"""Automated tests for Task 2: student_scores.py."""

from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ASSIGNMENT_DIR = Path(__file__).resolve().parents[1]
if str(ASSIGNMENT_DIR) not in sys.path:
    sys.path.insert(0, str(ASSIGNMENT_DIR))

from student_scores import (  # noqa: E402
    EmptyDatasetError,
    ScoreProcessingError,
    StudentScore,
    calculate_statistics,
    fetch_scores_data,
    generate_bar_chart,
    main,
    parse_and_validate_scores,
)


def _start_test_server(status_code: int, body: str):
    """Start an ephemeral local HTTP server returning mock student score JSON."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            encoded = body.encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def log_message(self, format, *args):  # noqa: A002
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_parse_validate_and_statistics_with_ties() -> None:
    payload = {
        "assessment": "Security Module Test",
        "max_score": 100,
        "students": [
            {"name": "Alice", "score": 95},
            {"name": "Bob", "score": 70},
            {"name": "Charlie", "score": 95},
            {"name": "Dana", "score": 70},
        ],
    }
    records, title = parse_and_validate_scores(payload)
    assert title == "Security Module Test"
    assert len(records) == 4

    stats = calculate_statistics(records)
    assert stats.count == 4
    assert stats.average_score == 82.5
    assert stats.highest_score == 95.0
    assert stats.lowest_score == 70.0
    assert stats.highest_students == ["Alice", "Charlie"]
    assert stats.lowest_students == ["Bob", "Dana"]


def test_empty_dataset_and_invalid_inputs() -> None:
    with pytest.raises(EmptyDatasetError):
        parse_and_validate_scores({"students": []})

    with pytest.raises(EmptyDatasetError):
        parse_and_validate_scores([])

    with pytest.raises(EmptyDatasetError):
        calculate_statistics([])

    # Missing name
    with pytest.raises(ScoreProcessingError, match="student name"):
        parse_and_validate_scores([{"name": "   ", "score": 80}])

    # Out-of-range score
    with pytest.raises(ScoreProcessingError, match="out of valid range"):
        parse_and_validate_scores([{"name": "Eve", "score": 105}])

    # Boolean score must be rejected (bool is a subclass of int in Python)
    with pytest.raises(ScoreProcessingError, match="invalid score"):
        parse_and_validate_scores([{"name": "Eve", "score": True}])


def test_live_http_api_and_png_generation(tmp_path: Path) -> None:
    sample_payload = {
        "assessment": "Live API Test",
        "students": [
            {"student_id": "S1", "name": "Aarav", "score": 88},
            {"student_id": "S2", "name": "Diya", "score": 94},
            {"student_id": "S3", "name": "Kabir", "score": 72},
        ],
    }
    server = _start_test_server(200, json.dumps(sample_payload))
    try:
        out_png = tmp_path / "scores_chart.png"
        exit_code = main(
            [
                "--api-url",
                f"http://127.0.0.1:{server.server_port}/scores",
                "--strict-api",
                "--output",
                str(out_png),
            ]
        )
        assert exit_code == 0
        assert out_png.exists()
        raw = out_png.read_bytes()
        assert raw.startswith(b"\x89PNG\r\n\x1a\n")
        assert len(raw) > 5000
    finally:
        server.shutdown()
        server.server_close()


def test_api_error_strict_vs_fallback(tmp_path: Path) -> None:
    err_server = _start_test_server(503, '{"error":"unavailable"}')
    try:
        url = f"http://127.0.0.1:{err_server.server_port}/scores"
        # Strict mode raises error on API failure
        with pytest.raises(ScoreProcessingError):
            fetch_scores_data(api_url=url, allow_fallback=False)

        # Fallback mode uses reproducible sample JSON when API fails
        payload, source_label = fetch_scores_data(api_url=url, allow_fallback=True)
        assert source_label.startswith("reproducible_sample")
        records, _ = parse_and_validate_scores(payload)
        assert len(records) == 7
    finally:
        err_server.shutdown()
        err_server.server_close()


def test_generate_bar_chart_direct(tmp_path: Path) -> None:
    records = [
        StudentScore(name="Student A", score=80.0),
        StudentScore(name="Student B", score=92.5),
    ]
    stats = calculate_statistics(records)
    chart = generate_bar_chart(
        records, stats, tmp_path / "direct.png", "Unit Test Chart"
    )
    assert chart.exists()
    assert chart.read_bytes().startswith(b"\x89PNG")
