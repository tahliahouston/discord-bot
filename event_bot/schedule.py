from calendar import monthrange
from datetime import datetime, timedelta


REMINDER_MINUTES = (1440, 60, 15)


def occurrence_near(event: dict, now: datetime) -> datetime | None:
    original = datetime.fromisoformat(event["starts_at"])
    if original.tzinfo is None:
        original = original.replace(tzinfo=now.tzinfo)
    recurrence = event["recurrence"]
    if recurrence == "none":
        return original
    if recurrence == "weekly":
        weeks = max(0, (now.date() - original.date()).days // 7)
        candidate = original + timedelta(weeks=weeks)
        while candidate < now:
            candidate += timedelta(weeks=1)
        return candidate
    year = max(now.year, original.year)
    day = min(original.day, monthrange(year, original.month)[1])
    candidate = original.replace(year=year, day=day)
    if candidate < now:
        year += 1
        candidate = original.replace(year=year, day=min(original.day, monthrange(year, original.month)[1]))
    return candidate


def due_reminders(event: dict, now: datetime):
    occurrence = occurrence_near(event, now)
    if occurrence is None:
        return []
    due = []
    for minutes in REMINDER_MINUTES:
        reminder_time = occurrence - timedelta(minutes=minutes)
        if reminder_time <= now < reminder_time + timedelta(minutes=2):
            due.append((occurrence, minutes))
    return due


def reminder_text(title: str, occurrence: datetime, minutes: int) -> str:
    when = {1440: "tomorrow", 60: "in one hour", 15: "in 15 minutes"}[minutes]
    return f"⏰ Hey! **{title}** is happening {when} — {occurrence:%A, %d %B at %H:%M}."

