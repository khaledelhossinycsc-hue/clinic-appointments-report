"""Weekly report metric calculations."""

from config import ALLOWED_DEPARTMENTS, ALLOWED_STATUSES, WEEK_END, WEEK_START


def _week_dates(start: str = WEEK_START, end: str = WEEK_END) -> list[str]:
    """Generate ISO dates between start and end inclusive (7-day week helper)."""
    s_y, s_m, s_d = (int(x) for x in start.split("-"))
    e_y, e_m, e_d = (int(x) for x in end.split("-"))
    dates: list[str] = []
    y, m, d = s_y, s_m, s_d
    while True:
        dates.append(f"{y:04d}-{m:02d}-{d:02d}")
        if (y, m, d) == (e_y, e_m, e_d):
            break
        d += 1
        max_d = 30 if m in {4, 6, 9, 11} else (29 if m == 2 else 31)
        if d > max_d:
            d = 1
            m += 1
            if m > 12:
                m = 1
                y += 1
    return dates


def build_report(clean_rows: list[dict], rejected_rows: list[dict]) -> dict:
    """Compute all required weekly report metrics."""
    rows_read = len(clean_rows) + len(rejected_rows)
    valid_count = len(clean_rows)
    rejected_count = len(rejected_rows)

    rejection_reasons: dict[str, int] = {}
    for rej in rejected_rows:
        for code in rej["reason_list"]:
            rejection_reasons[code] = rejection_reasons.get(code, 0) + 1

    dates_list = _week_dates()
    per_date = {d: 0 for d in dates_list}
    per_doctor: dict[str, int] = {}
    per_status = {s: 0 for s in sorted(ALLOWED_STATUSES)}
    revenue_by_dept = {dept: 0.0 for dept in sorted(ALLOWED_DEPARTMENTS)}
    unique_patients: set[str] = set()
    doctor_completed: dict[str, int] = {}
    doctor_noshow: dict[str, int] = {}

    total_completed_revenue = 0.0

    for row in clean_rows:
        d = row["date"]
        doc = row["doctor"]
        status = row["status"]
        dept = row["department"]
        fee = float(row["_fee_float"])

        if d in per_date:
            per_date[d] += 1
        per_doctor[doc] = per_doctor.get(doc, 0) + 1
        per_status[status] = per_status.get(status, 0) + 1
        unique_patients.add(row["patient_ref"])

        if status == "completed":
            revenue_by_dept[dept] = revenue_by_dept.get(dept, 0.0) + fee
            total_completed_revenue += fee
            doctor_completed[doc] = doctor_completed.get(doc, 0) + 1
        elif status == "no_show":
            doctor_noshow[doc] = doctor_noshow.get(doc, 0) + 1

    busiest_date = None
    if clean_rows:
        busiest_date = max(dates_list, key=lambda dt: (per_date[dt], dt))

    no_show_rate_per_doctor: dict[str, str | float] = {}
    for doc in sorted(per_doctor):
        comp = doctor_completed.get(doc, 0)
        noshow = doctor_noshow.get(doc, 0)
        denom = comp + noshow
        no_show_rate_per_doctor[doc] = "n/a" if denom == 0 else round((noshow / denom) * 100, 1)

    return {
        "rows_read": rows_read,
        "valid_rows": valid_count,
        "rejected_rows": rejected_count,
        "reconciliation_ok": rows_read == valid_count + rejected_count,
        "rejection_reasons": dict(sorted(rejection_reasons.items())),
        "appointments_per_date": per_date,
        "appointments_per_doctor": dict(sorted(per_doctor.items())),
        "count_per_status": per_status,
        "completed_revenue_by_department": {
            k: round(v, 2) for k, v in sorted(revenue_by_dept.items())
        },
        "total_completed_revenue": round(total_completed_revenue, 2),
        "unique_patients": len(unique_patients),
        "busiest_date": busiest_date,
        "no_show_rate_per_doctor": no_show_rate_per_doctor,
    }


def format_text_report(report: dict) -> str:
    """Format report dictionary into human-readable text."""
    lines = [
        "ClinicCheck Weekly Report",
        "=========================",
        f"Appointments per date ({WEEK_START} to {WEEK_END}):",
    ]
    for dt, cnt in report["appointments_per_date"].items():
        lines.append(f"  {dt}: {cnt}")

    lines.append("Appointments per doctor:")
    for doc, cnt in report["appointments_per_doctor"].items():
        lines.append(f"  {doc}: {cnt}")

    lines.append("Count per status:")
    for st, cnt in report["count_per_status"].items():
        lines.append(f"  {st}: {cnt}")

    lines.append("Completed revenue per department (EGP):")
    for dept, rev in report["completed_revenue_by_department"].items():
        lines.append(f"  {dept}: {rev:.2f}")
    lines.append(f"Total completed revenue (EGP): {report['total_completed_revenue']:.2f}")

    lines.append(f"Unique patients: {report['unique_patients']}")
    lines.append(f"Busiest date: {report['busiest_date'] or 'n/a'}")

    lines.append("No-show rate per doctor:")
    for doc, rate in report["no_show_rate_per_doctor"].items():
        suffix = "%" if isinstance(rate, (int, float)) else ""
        lines.append(f"  {doc}: {rate}{suffix}")

    lines.append("Rejection reason counts:")
    for code, cnt in report["rejection_reasons"].items():
        lines.append(f"  {code}: {cnt}")

    status_tag = "OK" if report["reconciliation_ok"] else "WARNING"
    lines.append(
        f"Rows read {report['rows_read']} = valid {report['valid_rows']} + rejected {report['rejected_rows']} ({status_tag})"
    )
    return "\n".join(lines) + "\n"