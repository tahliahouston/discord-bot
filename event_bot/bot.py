import asyncio
from datetime import datetime

import discord
from discord.ext import tasks

from .schedule import due_reminders, reminder_text


class EventBot(discord.Client):
    def __init__(self, database, config, google_calendar=None):
        super().__init__(intents=discord.Intents.default())
        self.database = database
        self.config = config
        self.google_calendar = google_calendar

    async def setup_hook(self):
        self.check_reminders.start()
        if self.google_calendar and self.google_calendar.configured:
            self.sync_google_calendar.start()

    async def on_ready(self):
        print(f"Discord connected as {self.user}")

    @tasks.loop(seconds=30)
    async def check_reminders(self):
        now = datetime.now(self.config.timezone)
        channel = self.get_channel(self.config.channel_id)
        if channel is None:
            try:
                channel = await self.fetch_channel(self.config.channel_id)
            except discord.DiscordException as error:
                print(f"Could not access reminder channel: {error}")
                return
        for event in self.database.events():
            for occurrence, minutes in due_reminders(event, now):
                occurrence_key = occurrence.isoformat()
                if self.database.was_sent(event["id"], occurrence_key, minutes):
                    continue
                try:
                    await channel.send(reminder_text(event["title"], occurrence, minutes))
                except discord.DiscordException as error:
                    print(f"Could not send reminder: {error}")
                else:
                    self.database.mark_sent(event["id"], occurrence_key, minutes)

    @check_reminders.before_loop
    async def before_reminders(self):
        await self.wait_until_ready()

    @tasks.loop(minutes=5)
    async def sync_google_calendar(self):
        try:
            events = await asyncio.to_thread(self.google_calendar.fetch)
            await asyncio.to_thread(self.database.sync_google_events, events)
            print(f"Google Calendar synced: {len(events)} upcoming events")
        except Exception as error:
            print(f"Google Calendar sync failed: {error}")

    @sync_google_calendar.before_loop
    async def before_google_sync(self):
        await self.wait_until_ready()

