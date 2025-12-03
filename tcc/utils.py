# tcc/utils.py

from pathlib import Path
from typing import Iterable, Mapping, Any
import json
import csv


OUTPUT_DIR = Path("tcc_output")


def ensure_output_dir() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR


def write_json(filename: str, data: Any) -> Path:
    out_dir = ensure_output_dir()
    path = out_dir / filename
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return path


def write_csv_from_mapping(
    filename: str,
    rows: Iterable[Mapping[str, Any]],
) -> Path:
    rows = list(rows)
    if not rows:
        return ensure_output_dir() / filename

    out_dir = ensure_output_dir()
    path = out_dir / filename
    fieldnames = list(rows[0].keys())

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return path

