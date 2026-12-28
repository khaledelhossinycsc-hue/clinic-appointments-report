"""Configuration constants for ClinicCheck Weekly Appointments Validator."""

REQUIRED_COLUMNS = [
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

ALLOWED_DEPARTMENTS = {"general", "dental", "pediatrics", "cardiology"}
ALLOWED_DURATIONS = {15, 30, 45, 60}
ALLOWED_STATUSES = {"scheduled", "completed", "cancelled", "no_show"}
BLOCKING_STATUSES = {"scheduled", "completed"}

WEEK_START = "2026-12-21"
WEEK_END = "2026-12-27"

OPENING_TIME = "08:00"
CLOSING_TIME = "20:00"

DAYS_IN_MONTH = {
    1: 31,
    2: 29,  # Brief allows Feb up to 29 without datetime module
    3: 31,
    4: 30,
    5: 31,
    6: 30,
    7: 31,
    8: 31,
    9: 30,
    10: 31,
    11: 30,
    12: 31,
}