"""Hand-verified fixture check script."""

from pathlib import Path
from loader import load_appointments_csv, normalise_row
from reporting import build_report
from validation import validate_and_partition

# Hand-calculated expected values for data/test_fixture.csv (replace before final submission):
EXPECTED_ROWS_READ = 10
EXPECTED_VALID = 4
EXPECTED_REJECTED = 6
EXPECTED_REVENUE_TOTAL = 900.0


def main() -> None:
    """Run validation and report checks against hand-calculated expectations."""
    fixture_path = Path(__file__).resolve().parent / "data" / "test_fixture.csv"
    rows = load_appointments_csv(fixture_path)
    clean_rows, rejected_rows = validate_and_partition(rows, normalise_row)
    report = build_report(clean_rows, rejected_rows)

    checks = [
        ("rows_read", report["rows_read"] == EXPECTED_ROWS_READ),
        ("valid_rows", report["valid_rows"] == EXPECTED_VALID),
        ("rejected_rows", report["rejected_rows"] == EXPECTED_REJECTED),
        ("reconciliation", report["reconciliation_ok"]),
        ("total_revenue", report["total_completed_revenue"] == EXPECTED_REVENUE_TOTAL),
    ]

    passed = 0
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'} - {name}")
        if ok:
            passed += 1

    print(f"Summary: {passed}/{len(checks)} checks passed.")


if __name__ == "__main__":
    main()