"""Safe CSV loading and text normalisation helpers."""

import csv
from pathlib import Path
from config import REQUIRED_COLUMNS


def load_appointments_csv(csv_path: Path) -> list[tuple[int, dict[str, str]]]:
    """Load appointments CSV with line numbers and validate required columns."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Input file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        missing = [col for col in REQUIRED_COLUMNS if col not in fieldnames]
        if missing:
            raise ValueError(f"Required column missing: {', '.join(missing)}")

        rows: list[tuple[int, dict[str, str]]] = []
        for line_no, raw_row in enumerate(reader, start=2):
            cleaned_raw = {
                col: ("" if raw_row.get(col) is None else str(raw_row.get(col)))
                for col in REQUIRED_COLUMNS
            }
            rows.append((line_no, cleaned_raw))
        return rows


def normalise_row(raw_row: dict[str, str]) -> dict[str, str]:
    """Return a normalised copy of a raw row without mutating the input."""
    doctor_parts = " ".join((raw_row.get("doctor") or "").strip().split())
    return {
        "appointment_id": (raw_row.get("appointment_id") or "").strip(),
        "patient_ref": (raw_row.get("patient_ref") or "").strip(),
        "doctor": doctor_parts.title(),
        "department": (raw_row.get("department") or "").strip().lower(),
        "date": (raw_row.get("date") or "").strip(),
        "time": (raw_row.get("time") or "").strip(),
        "duration_min": (raw_row.get("duration_min") or "").strip(),
        "status": (raw_row.get("status") or "").strip().lower(),
        "fee_egp": (raw_row.get("fee_egp") or "").strip(),
    }