from datetime import datetime, timedelta, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def compute_sla_deadline(hours: int = 48, from_time: datetime | None = None) -> datetime:
    base = ensure_utc(from_time) if from_time else utc_now()
    return base + timedelta(hours=hours)


def slots_overlap(
    start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime
) -> bool:
    return ensure_utc(start_a) < ensure_utc(end_b) and ensure_utc(end_a) > ensure_utc(start_b)


def hours_overdue(sla_deadline: datetime, now: datetime | None = None) -> float:
    ref = ensure_utc(now) if now else utc_now()
    delta = ref - ensure_utc(sla_deadline)
    return round(max(0.0, delta.total_seconds() / 3600.0), 1)
