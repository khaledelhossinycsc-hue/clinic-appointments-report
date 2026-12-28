"""CLI entry point for ClinicCheck Weekly Appointments Validator."""

from pathlib import Path
from loader import load_appointments_csv, normalise_row
from reporting import build_report
from validation import validate_and_partition
from writer import write_outputs


def run_pipeline(base_dir: Path) -> None:
    """Execute load -> validate -> report -> write workflow."""
    input_path = base_dir / "data" / "appointments_raw.csv"
    output_dir = base_dir / "output"

    rows = load_appointments_csv(input_path)
    clean_rows, rejected_rows = validate_and_partition(rows, normalise_row)
    report = build_report(clean_rows, rejected_rows)

    if not report["reconciliation_ok"]:
        print("WARNING: Reconciliation mismatch between rows read and valid + rejected.")

    write_outputs(output_dir, clean_rows, rejected_rows, report)
    print(
        f"Rows read {report['rows_read']} = valid {report['valid_rows']} + rejected {report['rejected_rows']}"
    )


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent
    try:
        run_pipeline(project_root)
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc))