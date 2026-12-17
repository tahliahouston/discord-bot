# Discord Event Coordinator

A free, local-first Python calendar that sends Discord reminders **one day, one hour, and 15 minutes** before an event. It supports one-off events, weekly routines such as gym sessions, and yearly events such as birthdays.

## What you need

- Python 3.11 or newer
- A Discord account and a server where you can manage bots
- The bot token and reminder channel ID (keep the token private)

No paid services, cloud hosting, or Hugging Face account are required. The app must be running on your laptop for reminders to be sent.

## 1. Create the Discord bot

1. Open the [Discord Developer Portal](https://discord.com/developers/applications) and select **New Application**.
2. Open **Bot**, select **Reset Token**, and copy the token somewhere private.
3. Open **OAuth2 → URL Generator**.
4. Select the `bot` scope and the **View Channels** and **Send Messages** permissions.
5. Open the generated URL and add the bot to your server.
6. In Discord, enable **User Settings → Advanced → Developer Mode**.
7. Right-click the channel that should receive reminders and select **Copy Channel ID**.

Do not paste your token into chat or commit it to Git.

## 2. Install and configure

From PowerShell in this repository:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set:

```dotenv
DISCORD_BOT_TOKEN=your-private-token
DISCORD_CHANNEL_ID=your-channel-id
APP_TIMEZONE=Africa/Johannesburg
WEB_HOST=127.0.0.1
WEB_PORT=8765
```

## 3. Run it

```powershell
python main.py
```

Open <http://127.0.0.1:8765> in a browser. Add events through the form and leave the PowerShell window running. Events are stored locally in `data/events.db`.

## Run the tests

```powershell
python -m unittest discover -s tests -v
```

## Privacy and reliability

- The web calendar listens only on this laptop by default.
- The bot token lives in `.env`, which Git ignores.
- Discord receives only the reminder message when it becomes due.
- If the laptop is asleep or the program is stopped at the scheduled time, that reminder cannot be sent. A free always-on option can be added later using hardware you already own.

## Optional: read-only Google Calendar sync

Google Calendar events can appear in the local calendar and receive the same Discord reminders. The app requests read-only access and cannot edit or delete Google events.

1. Open the [Google Cloud Console](https://console.cloud.google.com/) and create or select a project.
2. Open **APIs & Services → Library**, find **Google Calendar API**, and enable it.
3. Open **Google Auth Platform** and configure the consent screen. For a personal Google account, choose **External**, keep the app in testing mode, and add your own email under **Test users**.
4. Open **Google Auth Platform → Clients → Create Client**.
5. Choose **Desktop app**, create it, and download the JSON file.
6. Rename that downloaded file to `credentials.json` and place it in the repository root beside `main.py`.
7. Install the updated dependencies and restart:

```powershell
python -m pip install -r requirements.txt
python main.py
```

The first run opens a Google sign-in and consent page. After approval, `token.json` is created locally. Both credential files are ignored by Git. The bot fetches upcoming events from the primary calendar every five minutes. All-day Google events are treated as starting at 09:00 local time for Discord reminders.

To disconnect Google Calendar, stop the app and remove `token.json` and `credentials.json`.

<img width="1176" height="887" alt="image" src="https://github.com/user-attachments/assets/eb830e37-77bb-41af-b79a-98bca4609d45" />


<img width="602" height="87" alt="image" src="https://github.com/user-attachments/assets/d1b8e1fd-3274-4bd4-80c1-44c6bf841fcf" />

