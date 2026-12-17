from event_bot.bot import EventBot
from event_bot.config import ROOT, load_config
from event_bot.database import Database
from event_bot.google_calendar import GoogleCalendar
from event_bot.web import start_web


def main():
    try:
        config = load_config()
    except ValueError as error:
        raise SystemExit(f"Configuration error: {error}") from error
    database = Database(config.database)
    google_calendar = GoogleCalendar(ROOT, config.timezone, config.google_calendar_id)
    start_web(database, config.timezone, config.host, config.port)
    print(f"Calendar running at http://{config.host}:{config.port}")
    if google_calendar.configured:
        print("Google Calendar integration enabled")
    else:
        print("Google Calendar disabled (credentials.json not found)")
    EventBot(database, config, google_calendar).run(config.token, log_handler=None)


if __name__ == "__main__":
    main()

