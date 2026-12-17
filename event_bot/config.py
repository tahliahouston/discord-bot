from dataclasses import dataclass
from os import getenv
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


@dataclass(frozen=True)
class Config:
    token: str
    channel_id: int
    timezone: ZoneInfo
    host: str
    port: int
    database: Path
    google_calendar_id: str


def load_config() -> Config:
    token = getenv("DISCORD_BOT_TOKEN", "").strip()
    channel = getenv("DISCORD_CHANNEL_ID", "").strip()
    if not token or token == "put-your-token-here":
        raise ValueError("Set DISCORD_BOT_TOKEN in .env")
    if not channel.isdigit():
        raise ValueError("Set DISCORD_CHANNEL_ID to a numeric channel ID in .env")
    zone = ZoneInfo(getenv("APP_TIMEZONE", "Africa/Johannesburg"))
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    return Config(
        token=token,
        channel_id=int(channel),
        timezone=zone,
        host=getenv("WEB_HOST", "127.0.0.1"),
        port=int(getenv("WEB_PORT", "8765")),
        database=data_dir / "events.db",
        google_calendar_id=getenv("GOOGLE_CALENDAR_ID", "primary").strip() or "primary",
    )

