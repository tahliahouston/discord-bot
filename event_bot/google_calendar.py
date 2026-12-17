from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


class GoogleCalendar:
    def __init__(self, root: Path, timezone_info, calendar_id: str = "primary"):
        self.credentials_path = root / "credentials.json"
        self.token_path = root / "token.json"
        self.timezone = timezone_info
        self.calendar_id = calendar_id

    @property
    def configured(self):
        return self.credentials_path.exists()

    def _credentials(self):
        credentials = None
        if self.token_path.exists():
            credentials = Credentials.from_authorized_user_file(self.token_path, SCOPES)
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        elif not credentials or not credentials.valid:
            flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
            credentials = flow.run_local_server(port=0)
        self.token_path.write_text(credentials.to_json(), encoding="utf-8")
        return credentials

    def fetch(self):
        if not self.configured:
            return []
        service = build("calendar", "v3", credentials=self._credentials(), cache_discovery=False)
        now = datetime.now(timezone.utc)
        result = service.events().list(
            calendarId=self.calendar_id,
            timeMin=(now - timedelta(days=1)).isoformat(),
            timeMax=(now + timedelta(days=180)).isoformat(),
            singleEvents=True,
            orderBy="startTime",
            showDeleted=False,
        ).execute()
        values = []
        for event in result.get("items", []):
            start_data = event.get("start", {})
            if "dateTime" in start_data:
                starts_at = datetime.fromisoformat(start_data["dateTime"].replace("Z", "+00:00")).astimezone(self.timezone)
            elif "date" in start_data:
                starts_at = datetime.combine(date.fromisoformat(start_data["date"]), time(hour=9), self.timezone)
            else:
                continue
            values.append({
                "external_id": f"{event['id']}:{starts_at.isoformat()}",
                "title": event.get("summary", "Untitled Google event"),
                "starts_at": starts_at.isoformat(),
                "notes": event.get("description", ""),
            })
        return values
