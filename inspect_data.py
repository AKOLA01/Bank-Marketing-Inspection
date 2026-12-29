"""Generate a reproducible data-quality report for bankmarketing.csv."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
import json
from pathlib import Path
from typing import Any

import pandas as pd

EXPECTED_COLUMNS = [
    "age", "job", "marital", "education", "default", "housing", "loan",
    "contact", "month", "day_of_week", "duration", "campaign", "pdays",
    "previous", "poutcome", "emp.var.rate", "cons.price.idx", "cons.conf.idx",
    "euribor3m", "nr.employed", "y",
]


def _validate_csv_headers(csv_path: Path) -> None:
    """Reject duplicate source headers before pandas can rename them."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as source:
        try:
            headers = next(csv.reader(source))
        except StopIteration:
            return

    normalized = [str(column).strip() for column in headers]
    header_counts = Counter(normalized)
    duplicate_columns = sorted(
        name for name, count in header_counts.items() if count > 1
    )
    if duplicate_columns:
        names = ", ".join(repr(column) for column in duplicate_columns)
        raise ValueError(
            f"Duplicate column names after trimming whitespace: {names}"
        )


def inspect_dataset(path: str | Path) -> dict[str, Any]:
    """Return schema, missingness, duplicate, target and category diagnostics."""
    csv_path = Path(path)
    if not csv_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    _validate_csv_headers(csv_path)
    frame = pd.read_csv(csv_path)
    frame.columns = [str(column).strip() for column in frame.columns]
    duplicate_columns = sorted(
        set(frame.columns[frame.columns.duplicated(keep=False)].tolist())
    )
    if duplicate_columns:
        names = ", ".join(repr(column) for column in duplicate_columns)
        raise ValueError(
            f"Duplicate column names after trimming whitespace: {names}"
        )
    if frame.empty:
        raise ValueError("Dataset is empty.")

    missing_columns = sorted(set(EXPECTED_COLUMNS) - set(frame.columns))
    extra_columns = sorted(set(frame.columns) - set(EXPECTED_COLUMNS))
    target_counts: dict[str, int] = {}
    invalid_targets: list[str] = []
    missing_target_values = 0
    if "y" in frame.columns:
        target = frame["y"].astype("string").str.strip().str.lower()
        missing_target_values = int(target.isna().sum())
        target_counts = {
            str(label): int(count)
            for label, count in target.value_counts(dropna=False).items()
        }
        invalid_targets = sorted(
            str(value) for value in target.dropna().unique()
            if value not in {"yes", "no"}
        )

    unknown_counts = {
        column: int(frame[column].astype("string").str.strip().str.lower().eq("unknown").sum())
        for column in frame.select_dtypes(include=["object", "string", "category"]).columns
    }

    return {
        "source_file": csv_path.name,
        "rows": int(len(frame)),
        "column_count": int(len(frame.columns)),
        "expected_column_count": len(EXPECTED_COLUMNS),
        "missing_columns": missing_columns,
        "extra_columns": extra_columns,
        "missing_values": {
            str(column): int(count)
            for column, count in frame.isna().sum().items()
        },
        "duplicate_rows": int(frame.duplicated().sum()),
        "target_distribution": target_counts,
        "invalid_target_values": invalid_targets,
        "missing_target_values": missing_target_values,
        "unknown_category_counts": unknown_counts,
        "schema_valid": not missing_columns and not extra_columns,
        "target_valid": (
            "y" in frame.columns
            and missing_target_values == 0
            and not invalid_targets
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect the Bank Marketing CSV and write a JSON quality report."
    )
    parser.add_argument("--data", type=Path, default=Path("bankmarketing.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs/data_quality.json"))
    args = parser.parse_args()

    report = inspect_dataset(args.data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Rows: {report['rows']:,}")
    print(f"Columns: {report['column_count']} (expected {report['expected_column_count']})")
    print(f"Duplicate rows: {report['duplicate_rows']:,}")
    print(f"Schema valid: {report['schema_valid']}")
    print(f"Target valid: {report['target_valid']}")
    print(f"Quality report: {args.output}")

    if not report["schema_valid"] or not report["target_valid"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
