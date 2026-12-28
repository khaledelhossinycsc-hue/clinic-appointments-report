"""Rule-based validation functions returning reason codes."""

from config import (
    ALLOWED_DEPARTMENTS,
    ALLOWED_DURATIONS,
    ALLOWED_STATUSES,
    BLOCKING_STATUSES,
    CLOSING_TIME,
    DAYS_IN_MONTH,
    OPENING_TIME,
    WEEK_END,
    WEEK_START,
)


def validate_patient_ref(patient_ref: str) -> bool:
    """Return True if patient_ref is 'P' followed by one or more digits."""
    return len(patient_ref) >= 2 and patient_ref[0] == "P" and patient_ref[1:].isdigit()


def parse_iso_date(date_str: str) -> bool:
    """Validate YYYY-MM-DD calendar structure without datetime."""
    parts = date_str.split("-")
    if len(parts) != 3:
        return False
    year, month, day = parts
    if not (len(year) == 4 and len(month) == 2 and len(day) == 2):
        return False
    if not (year.isdigit() and month.isdigit() and day.isdigit()):
        return False
    m_int = int(month)
    d_int = int(day)
    if not (1 <= m_int <= 12):
        return False
    max_day = DAYS_IN_MONTH[m_int]
    return 1 <= d_int <= max_day


def parse_hh_mm(time_str: str) -> bool:
    """Validate 24-hour HH:MM format."""
    parts = time_str.split(":")
    if len(parts) != 2:
        return False
    hour, minute = parts
    if not (len(hour) == 2 and len(minute) == 2):
        return False
    if not (hour.isdigit() and minute.isdigit()):
        return False
    return 0 <= int(hour) <= 23 and 0 <= int(minute) <= 59


def parse_duration(raw_duration: str) -> int | None:
    """Parse duration_min after stripping optional trailing 'min'."""
    cleaned = raw_duration.lower().replace("min", "").strip()
    try:
        return int(cleaned)
    except ValueError:
        return None


def parse_fee(raw_fee: str) -> float | None:
    """Parse fee_egp after removing 'EGP' (any case) and commas."""
    cleaned = raw_fee.upper().replace("EGP", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def validate_and_partition(
    rows: list[tuple[int, dict[str, str]]],
    normalise_fn,
) -> tuple[list[dict], list[dict]]:
    """Validate all rows, collecting all reason codes per row and tracking state."""
    seen_ids: set[str] = set()
    booked_slots: set[tuple[str, str, str]] = set()
    clean_rows: list[dict] = []
    rejected_rows: list[dict] = []

    for line_no, raw_row in rows:
        norm = normalise_fn(raw_row)
        reasons: list[str] = []

        app_id = norm["appointment_id"]
        if not app_id:
            reasons.append("MISSING_ID")
        elif app_id in seen_ids:
            reasons.append("DUPLICATE_ID")

        if not validate_patient_ref(norm["patient_ref"]):
            reasons.append("BAD_PATIENT_REF")

        if not norm["doctor"]:
            reasons.append("MISSING_DOCTOR")

        if norm["department"] not in ALLOWED_DEPARTMENTS:
            reasons.append("UNKNOWN_DEPARTMENT")

        date_ok = parse_iso_date(norm["date"])
        if not date_ok:
            reasons.append("BAD_DATE")
        elif not (WEEK_START <= norm["date"] <= WEEK_END):
            reasons.append("DATE_OUTSIDE_WEEK")

        time_ok = parse_hh_mm(norm["time"])
        if not time_ok:
            reasons.append("BAD_TIME")
        elif not (OPENING_TIME <= norm["time"] <= CLOSING_TIME):
            reasons.append("OUTSIDE_HOURS")

        duration_val = parse_duration(norm["duration_min"])
        if duration_val is None or duration_val not in ALLOWED_DURATIONS:
            reasons.append("BAD_DURATION")

        status_ok = norm["status"] in ALLOWED_STATUSES
        if not status_ok:
            reasons.append("UNKNOWN_STATUS")

        fee_val = parse_fee(norm["fee_egp"])
        if fee_val is None or fee_val < 0:
            reasons.append("BAD_FEE")
        elif status_ok and norm["status"] == "completed" and fee_val <= 0:
            reasons.append("BAD_FEE")

        slot = (norm["doctor"], norm["date"], norm["time"])
        if (
            norm["doctor"]
            and date_ok
            and time_ok
            and status_ok
            and norm["status"] in BLOCKING_STATUSES
            and slot in booked_slots
        ):
            reasons.append("DOUBLE_BOOKING")

        if reasons:
            rejected_rows.append(
                {
                    "row_number": line_no,
                    "appointment_id": raw_row.get("appointment_id", ""),
                    "reasons": ";".join(reasons),
                    "reason_list": reasons,
                }
            )
        else:
            seen_ids.add(app_id)
            if norm["status"] in BLOCKING_STATUSES:
                booked_slots.add(slot)
            clean_rows.append(
                {
                    "appointment_id": app_id,
                    "patient_ref": norm["patient_ref"],
                    "doctor": norm["doctor"],
                    "department": norm["department"],
                    "date": norm["date"],
                    "time": norm["time"],
                    "duration_min": duration_val,
                    "status": norm["status"],
                    "fee_egp": f"{fee_val:.2f}",
                    "_fee_float": fee_val,
                }
            )

    return clean_rows, rejected_rows