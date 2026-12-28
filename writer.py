"""Output writers for clean CSV, rejected CSV, text report, and JSON report."""

import csv
import json
from pathlib import Path
from reporting import format_text_report


def write_outputs(
    output_dir: Path,
    clean_rows: list[dict],
    rejected_rows: list[dict],
    report: dict,
) -> None:
    """Create output directory if needed and write all four output files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    clean_path = output_dir / "clean_appointments.csv"
    clean_fields = [
        "appointment_id",
        "patient_ref",
        "doctor",
        "department",
        "date",
        "time",
        "duration_min",
        "status",
        "fee_egp",
    ]
    with clean_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=clean_fields)
        writer.writeheader()
        for row in clean_rows:
            writer.writerow({k: row[k] for k in clean_fields})

    rejected_path = output_dir / "rejected_appointments.csv"
    rejected_fields = ["row_number", "appointment_id", "reasons"]
    with rejected_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rejected_fields)
        writer.writeheader()
        for row in rejected_rows:
            writer.writerow({k: row[k] for k in rejected_fields})

    txt_path = output_dir / "weekly_report.txt"
    with txt_path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(format_text_report(report))

    json_path = output_dir / "weekly_report.json"
    with json_path.open("w", encoding="utf-8", newline="") as handle:
        json.dump(report, handle, indent=2)