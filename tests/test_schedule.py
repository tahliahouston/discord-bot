import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from event_bot.schedule import due_reminders, occurrence_near, reminder_text


ZONE = ZoneInfo("Africa/Johannesburg")


class ScheduleTests(unittest.TestCase):
    def test_one_day_reminder(self):
        event = {"starts_at": "2026-12-18T10:00:00+02:00", "recurrence": "none"}
        due = due_reminders(event, datetime(2026, 12, 17, 10, 0, 30, tzinfo=ZONE))
        self.assertEqual(due[0][1], 1440)

    def test_weekly_rolls_forward(self):
        event = {"starts_at": "2026-12-01T18:00:00+02:00", "recurrence": "weekly"}
        result = occurrence_near(event, datetime(2026, 12, 16, 12, tzinfo=ZONE))
        self.assertEqual(result.date().isoformat(), "2026-12-22")

    def test_message(self):
        value = reminder_text("Gym", datetime(2026, 12, 18, 9, tzinfo=ZONE), 15)
        self.assertIn("Gym", value)
        self.assertIn("15 minutes", value)


if __name__ == "__main__":
    unittest.main()

