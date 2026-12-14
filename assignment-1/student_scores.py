"""Task 2: Fetch student test scores from an API, compute summary stats, and save a bar chart.

Usage:
    python student_scores.py
    python student_scores.py --api-url http://127.0.0.1:8000/api/scores --strict-api
    python student_scores.py --output outputs/student_scores.png
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import requests  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_FALLBACK_PATH = BASE_DIR / "sample_data" / "student_scores.json"
DEFAULT_OUTPUT_PNG = BASE_DIR / "outputs" / "student_scores.png"
DEFAULT_TIMEOUT_SECONDS = 10.0

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


class ScoreProcessingError(Exception):
    """Raised when student score API retrieval, parsing, or validation fails."""


class EmptyDatasetError(ScoreProcessingError):
    """Raised when the dataset contains zero valid student score records."""


@dataclass(frozen=True)
class StudentScore:
    """Validated student score record."""

    name: str
    score: float
    student_id: Optional[str] = None


@dataclass(frozen=True)
class ScoreStatistics:
    """Computed aggregate metrics over validated student scores."""

    count: int
    average_score: float
    highest_score: float
    lowest_score: float
    highest_students: list[str]
    lowest_students: list[str]


def parse_and_validate_scores(
    payload: Any,
    max_score: float = 100.0,
) -> tuple[list[StudentScore], str]:
    """Validate and extract student scores from parsed JSON payload.

    Supported shapes:
      - {"assessment": "...", "max_score": 100, "students": [{"name": ..., "score": ...}]}
      - [{"name": ..., "score": ...}, ...]

    Returns:
        Tuple of (validated list of StudentScore, assessment_title).

    Raises:
        EmptyDatasetError: If there are zero student records.
        ScoreProcessingError: If payload structure or individual records are invalid.
    """
    assessment_title = "Student Test Scores"

    if isinstance(payload, dict):
        if isinstance(payload.get("assessment"), str) and payload["assessment"].strip():
            assessment_title = payload["assessment"].strip()
        if "max_score" in payload and not isinstance(payload["max_score"], bool):
            try:
                parsed_max = float(payload["max_score"])
                if math.isfinite(parsed_max) and parsed_max > 0:
                    max_score = parsed_max
            except (TypeError, ValueError) as exc:
                raise ScoreProcessingError("Invalid 'max_score' in payload.") from exc
        raw_students = payload.get("students")
        if raw_students is None and isinstance(payload.get("data"), list):
            raw_students = payload["data"]
    elif isinstance(payload, list):
        raw_students = payload
    else:
        raise ScoreProcessingError(
            "Payload must be a JSON list or an object containing 'students'."
        )

    if not isinstance(raw_students, list):
        raise ScoreProcessingError("Expected 'students' field to be a list.")

    if len(raw_students) == 0:
        raise EmptyDatasetError("Student score dataset is empty.")

    validated: list[StudentScore] = []
    for idx, entry in enumerate(raw_students, start=1):
        if not isinstance(entry, dict):
            raise ScoreProcessingError(f"Record #{idx} is not a JSON object.")

        raw_name = entry.get("name") or entry.get("student_name")
        if not isinstance(raw_name, str) or not raw_name.strip():
            raise ScoreProcessingError(
                f"Record #{idx} is missing a valid student name."
            )
        clean_name = " ".join(raw_name.split())

        raw_score = entry.get("score")
        if raw_score is None or isinstance(raw_score, bool):
            raise ScoreProcessingError(
                f"Record #{idx} ({clean_name}) has an invalid score."
            )

        try:
            score = float(raw_score)
        except (TypeError, ValueError) as exc:
            raise ScoreProcessingError(
                f"Record #{idx} ({clean_name}) has non-numeric score '{raw_score}'."
            ) from exc

        if not math.isfinite(score) or not (0.0 <= score <= max_score):
            raise ScoreProcessingError(
                f"Record #{idx} ({clean_name}) score {score} is out of valid range [0, {max_score}]."
            )

        sid = entry.get("student_id")
        clean_sid = str(sid).strip() if sid is not None and str(sid).strip() else None
        validated.append(
            StudentScore(name=clean_name, score=round(score, 2), student_id=clean_sid)
        )

    return validated, assessment_title


def fetch_scores_data(
    api_url: Optional[str],
    fallback_path: Path = DEFAULT_FALLBACK_PATH,
    allow_fallback: bool = True,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> tuple[Any, str]:
    """Fetch student score JSON from an HTTP API or fall back to reproducible local data.

    Returns:
        Tuple of (parsed JSON payload, data_source_label).
    """
    if api_url:
        if not api_url.startswith(("http://", "https://")):
            raise ScoreProcessingError("api_url must start with http:// or https://.")
        try:
            response = requests.get(
                api_url,
                headers={
                    "Accept": "application/json",
                    "User-Agent": "AccuKnox-Assessment/1.0",
                },
                timeout=timeout,
            )
            response.raise_for_status()
            return response.json(), f"live_api ({api_url})"
        except (requests.RequestException, ValueError) as exc:
            if not allow_fallback:
                raise ScoreProcessingError(
                    f"Failed to retrieve valid JSON from API: {exc}"
                ) from exc
            logger.warning(
                "Live API unavailable (%s). Falling back to %s.", exc, fallback_path
            )
    elif not allow_fallback:
        raise ScoreProcessingError("No API URL provided and fallback is disabled.")
    else:
        logger.info(
            "No live API URL configured; loading reproducible dataset from %s.",
            fallback_path,
        )

    if not fallback_path.exists():
        raise ScoreProcessingError(
            f"Fallback sample data file not found: {fallback_path}"
        )

    try:
        with fallback_path.open("r", encoding="utf-8") as handle:
            return json.load(handle), f"reproducible_sample ({fallback_path.name})"
    except (OSError, ValueError) as exc:
        raise ScoreProcessingError(f"Failed to read fallback dataset: {exc}") from exc


def calculate_statistics(records: list[StudentScore]) -> ScoreStatistics:
    """Calculate overall average, highest, and lowest scores (including tie names)."""
    if not records:
        raise EmptyDatasetError(
            "Cannot calculate statistics on an empty student score list."
        )

    scores = [item.score for item in records]
    average_score = round(sum(scores) / len(scores), 2)
    highest_score = max(scores)
    lowest_score = min(scores)

    highest_students = [item.name for item in records if item.score == highest_score]
    lowest_students = [item.name for item in records if item.score == lowest_score]

    return ScoreStatistics(
        count=len(records),
        average_score=average_score,
        highest_score=highest_score,
        lowest_score=lowest_score,
        highest_students=highest_students,
        lowest_students=lowest_students,
    )


def generate_bar_chart(
    records: list[StudentScore],
    stats: ScoreStatistics,
    output_path: Path = DEFAULT_OUTPUT_PNG,
    title: str = "Student Test Scores",
) -> Path:
    """Create and save a labeled Matplotlib bar chart displaying student scores."""
    if not records:
        raise EmptyDatasetError("Cannot render chart for an empty dataset.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    names = [item.name for item in records]
    scores = [item.score for item in records]

    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)

    bar_colors = []
    for score in scores:
        if score == stats.highest_score:
            bar_colors.append("#2E8B57")  # Highest score highlight
        elif score == stats.lowest_score:
            bar_colors.append("#D9534F")  # Lowest score highlight
        else:
            bar_colors.append("#2F6BFF")

    bars = ax.bar(
        names, scores, color=bar_colors, edgecolor="#1F2937", linewidth=0.8, width=0.58
    )
    ax.axhline(
        stats.average_score,
        color="#F59E0B",
        linestyle="--",
        linewidth=1.8,
        label=f"Overall Average ({stats.average_score:.2f})",
    )

    for bar, value in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 1.2,
            f"{value:.1f}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#111827",
        )

    upper_limit = max(105.0, stats.highest_score + 12.0)
    ax.set_ylim(0, upper_limit)
    ax.set_xlabel("Student Name", fontsize=11, fontweight="bold")
    ax.set_ylabel("Test Score", fontsize=11, fontweight="bold")
    ax.set_title(
        f"{title} (Avg: {stats.average_score:.2f} | High: {stats.highest_score:.1f} | Low: {stats.lowest_score:.1f})",
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.set_axisbelow(True)
    plt.xticks(rotation=20, ha="right")
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()

    fig.savefig(str(output_path), format="png")
    plt.close(fig)
    return output_path


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Fetch student test scores from an API, compute statistics, and generate a PNG bar chart."
    )
    parser.add_argument(
        "--api-url",
        default=os.getenv("STUDENT_SCORES_API_URL"),
        help="Optional HTTP endpoint returning student scores JSON.",
    )
    parser.add_argument(
        "--fallback-file",
        type=Path,
        default=DEFAULT_FALLBACK_PATH,
        help="Path to reproducible local JSON sample data if live API is unavailable.",
    )
    parser.add_argument(
        "--strict-api",
        action="store_true",
        help="Disable fallback sample data and fail if the live API cannot be reached.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PNG,
        help="Output PNG path for the generated Matplotlib bar chart.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entrypoint for Task 2."""
    args = build_arg_parser().parse_args(argv)
    try:
        payload, source_label = fetch_scores_data(
            api_url=args.api_url,
            fallback_path=args.fallback_file,
            allow_fallback=not args.strict_api,
        )
        records, assessment_title = parse_and_validate_scores(payload)
        stats = calculate_statistics(records)
        chart_path = generate_bar_chart(
            records=records,
            stats=stats,
            output_path=args.output,
            title=assessment_title,
        )
    except ScoreProcessingError as exc:
        logger.error("Score processing failed: %s", exc)
        return 1

    print("\n=== Student Scores Report ===")
    print(f"Data Source    : {source_label}")
    print(f"Assessment     : {assessment_title}")
    print(f"Total Students : {stats.count}")
    print(f"Average Score  : {stats.average_score:.2f}")
    print(
        f"Highest Score  : {stats.highest_score:.2f} ({', '.join(stats.highest_students)})"
    )
    print(
        f"Lowest Score   : {stats.lowest_score:.2f} ({', '.join(stats.lowest_students)})"
    )
    print(f"Chart Saved To : {chart_path}")
    print("\nIndividual Student Scores:")
    for item in records:
        sid_prefix = f"[{item.student_id}] " if item.student_id else ""
        print(f"  - {sid_prefix}{item.name}: {item.score:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
