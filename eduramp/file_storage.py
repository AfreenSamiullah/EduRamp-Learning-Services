"""
File-based persistence layer for EduRamp LMS.
All data is stored as pipe-delimited plain-text files.
"""

from pathlib import Path
from typing import List, Dict, Tuple

# Base data directory (absolute path for safety)
DATA_DIR = Path(__file__).resolve().parent / "data"


def _ensure_data_dir() -> None:
    """Ensure the data directory exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_path(filename: str) -> Path:
    """Return full path to a data file, ensuring directory exists."""
    _ensure_data_dir()
    return DATA_DIR / filename


def read_records(filename: str, fields: Tuple[str, ...]) -> List[Dict[str, str]]:
    """
    Read records from a pipe-delimited file.
    Returns a list of dictionaries keyed by the provided field names.
    """
    path = get_path(filename)
    records: List[Dict[str, str]] = []

    try:
        with path.open("r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if not line:
                    continue  # Skip empty lines

                parts = line.split("|")

                if len(parts) != len(fields):
                    continue  # Skip malformed lines

                records.append(dict(zip(fields, parts)))

    except FileNotFoundError:
        pass  # First run — file doesn't exist yet

    except OSError as e:
        print(f"  [Warning] Could not read '{filename}': {e}")

    return records


def write_records(filename: str, records: List[Dict[str, str]], fields: Tuple[str, ...]) -> None:
    """
    Write a list of dictionaries to a pipe-delimited file
    using the specified field order.
    """
    path = get_path(filename)

    try:
        with path.open("w", encoding="utf-8") as file:
            for record in records:
                line = "|".join(str(record.get(field, "")) for field in fields)
                file.write(line + "\n")

    except OSError as e:
        print(f"  [Error] Could not write '{filename}': {e}")