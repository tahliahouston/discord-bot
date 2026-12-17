from calendar import Calendar, month_name, monthrange
from datetime import datetime, timedelta
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlencode, urlparse


STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Space+Grotesk:wght@400;600;700&display=swap');
:root{--bg:#070816;--panel:#10132a;--cyan:#20f6ff;--pink:#ff3cac;--yellow:#ffe45c;--purple:#8b5cf6;--ink:#f5f7ff;--muted:#949cc9}
*{box-sizing:border-box}body{margin:0;min-height:100vh;color:var(--ink);font-family:'Space Grotesk',system-ui,sans-serif;background:radial-gradient(circle at 15% 10%,#24104f 0,transparent 25%),radial-gradient(circle at 85% 25%,#053c4b 0,transparent 28%),linear-gradient(#080916,#05050d);background-attachment:fixed}
body:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.13;background-image:linear-gradient(rgba(32,246,255,.4) 1px,transparent 1px),linear-gradient(90deg,rgba(32,246,255,.4) 1px,transparent 1px);background-size:38px 38px;mask-image:linear-gradient(to bottom,transparent,#000)}
main{position:relative;max-width:1180px;margin:auto;padding:42px 22px 70px}.top{display:flex;justify-content:space-between;gap:20px;align-items:center;margin-bottom:28px}.eyebrow{font-family:'Press Start 2P',monospace;color:var(--yellow);font-size:.62rem;letter-spacing:2px}.title{font-family:'Press Start 2P',monospace;font-size:clamp(1.45rem,4vw,2.65rem);line-height:1.35;margin:12px 0;text-shadow:3px 3px 0 #7b1c72,0 0 20px rgba(255,60,172,.65)}.subtitle{color:var(--muted);margin:0}.status{white-space:nowrap;padding:10px 14px;border:1px solid var(--cyan);border-radius:999px;color:var(--cyan);box-shadow:0 0 14px rgba(32,246,255,.25);font-weight:700;font-size:.85rem}.dot{display:inline-block;width:8px;height:8px;margin-right:8px;background:#55ff8a;border-radius:50%;box-shadow:0 0 9px #55ff8a}
.layout{display:grid;grid-template-columns:330px 1fr;gap:24px}.panel{background:linear-gradient(145deg,rgba(24,28,59,.94),rgba(12,15,34,.96));border:1px solid #343b70;border-radius:18px;padding:22px;box-shadow:0 20px 55px rgba(0,0,0,.35),inset 0 1px rgba(255,255,255,.04)}.panel h2{font-family:'Press Start 2P',monospace;font-size:.82rem;line-height:1.6;color:var(--cyan);margin:0 0 20px}.field{margin:15px 0}label{display:block;margin-bottom:7px;color:#cbd0f0;font-size:.88rem;font-weight:700}input,select,textarea{width:100%;padding:12px 13px;border:1px solid #424b82;border-radius:9px;background:#090c20;color:#fff;font:inherit;outline:0}input:focus,select:focus,textarea:focus{border-color:var(--cyan);box-shadow:0 0 0 3px rgba(32,246,255,.12)}textarea{resize:vertical}.date-time{display:grid;grid-template-columns:1.3fr .8fr;gap:9px}.quick{display:flex;flex-wrap:wrap;gap:7px;margin-top:8px}.quick button{padding:6px 9px;border:1px solid #46518a;border-radius:999px;background:#0b0e26;color:#aeb8e9;font:600 .72rem 'Space Grotesk';cursor:pointer}.quick button:hover,.quick button.active{border-color:var(--cyan);color:var(--cyan);box-shadow:0 0 10px rgba(32,246,255,.2)}.primary{width:100%;padding:13px;border:0;border-radius:9px;background:linear-gradient(90deg,var(--pink),var(--purple));color:white;font:700 .92rem 'Space Grotesk';cursor:pointer;box-shadow:0 0 20px rgba(255,60,172,.3);transition:.2s}.primary:hover{transform:translateY(-2px);filter:brightness(1.12)}.hint{display:flex;gap:9px;margin-top:18px;padding:12px;border-radius:10px;background:rgba(32,246,255,.06);color:var(--muted);font-size:.8rem;line-height:1.45}
.calendar-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}.month{font-family:'Press Start 2P',monospace;color:var(--yellow);font-size:.9rem}.nav{display:flex;gap:8px}.nav a{display:grid;place-items:center;width:38px;height:34px;border:1px solid #48528e;border-radius:8px;color:var(--cyan);text-decoration:none;background:#0a0d22}.weekdays,.days{display:grid;grid-template-columns:repeat(7,1fr);gap:7px}.weekday{text-align:center;color:var(--muted);font-size:.7rem;font-weight:700;padding:7px 0}.day{min-height:92px;padding:8px;border:1px solid #2e3562;border-radius:9px;background:rgba(7,9,24,.68);overflow:hidden}.day.out{opacity:.26}.day.today{border-color:var(--pink);box-shadow:inset 0 0 18px rgba(255,60,172,.12)}.num{font-weight:700;font-size:.78rem;color:#b8bee6}.today .num{display:inline-grid;place-items:center;width:23px;height:23px;border-radius:50%;background:var(--pink);color:white}.chip{display:block;margin-top:5px;padding:4px 5px;border-left:3px solid var(--cyan);border-radius:3px;background:rgba(32,246,255,.11);color:#e7fdff;font-size:.66rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.chip.yearly{border-color:var(--pink);background:rgba(255,60,172,.11)}.chip.weekly{border-color:var(--yellow);background:rgba(255,228,92,.09)}
.upcoming{margin-top:24px}.event{display:grid;grid-template-columns:54px 1fr auto;align-items:center;gap:14px;padding:13px 0;border-bottom:1px solid #2c335d}.event:last-child{border:0}.datebox{text-align:center;border:1px solid #424b7a;border-radius:9px;padding:7px 4px;background:#0a0d20}.datebox b{display:block;color:var(--pink);font-size:1.15rem}.datebox span{font-size:.64rem;color:var(--muted)}.event h3{margin:0 0 3px;font-size:.96rem}.meta{color:var(--muted);font-size:.78rem}.delete{border:1px solid #5a3457;background:transparent;color:#ff8dca;border-radius:7px;padding:7px 9px;cursor:pointer}.empty{color:var(--muted);text-align:center;padding:25px}
@media(max-width:800px){.layout{grid-template-columns:1fr}.status{display:none}.day{min-height:72px;padding:5px}.chip{font-size:0;height:7px;padding:0;border-left:0;background:var(--cyan)!important}.chip.yearly{background:var(--pink)!important}.chip.weekly{background:var(--yellow)!important}}@media(max-width:480px){main{padding:28px 12px}.panel{padding:15px}.weekdays,.days{gap:3px}.weekday{font-size:.55rem}.day{min-height:57px}.event{grid-template-columns:46px 1fr auto}}

/* Botanical Daylight theme */
:root{--bg:#f5f0df;--panel:#fffdf5;--cyan:#55745d;--pink:#b46f58;--yellow:#d5a94e;--purple:#71866e;--ink:#26382b;--muted:#6e7d70}
body{color:var(--ink);font-family:"Times New Roman",Times,serif;background:radial-gradient(circle at 82% 5%,rgba(244,211,126,.42),transparent 25%),radial-gradient(circle at 8% 55%,rgba(154,181,145,.28),transparent 30%),linear-gradient(145deg,#fbf7e9,#edf2e4);background-attachment:fixed}
body:before{opacity:.2;background-image:radial-gradient(circle,rgba(74,105,79,.28) 1px,transparent 1.5px);background-size:28px 28px;mask-image:linear-gradient(to bottom,#000,transparent 75%)}
.top{margin-bottom:24px}.eyebrow{font-family:"Times New Roman",Times,serif;color:#49684f;font-size:.86rem;letter-spacing:3px;font-weight:700}.title{font-family:"Times New Roman",Times,serif;text-shadow:none}.status{border-color:#78957c;color:#49684f;background:rgba(255,253,245,.72);box-shadow:0 8px 25px rgba(77,105,81,.12)}.dot{background:#719b6f;box-shadow:0 0 0 4px rgba(113,155,111,.16)}
.panel{background:rgba(255,253,245,.93);border:1px solid #d9dfca;border-radius:30px 18px 28px 20px;box-shadow:0 18px 45px rgba(76,91,65,.12),inset 0 1px rgba(255,255,255,.8)}.panel:nth-child(even){border-radius:20px 32px 18px 28px}.panel h2{font-family:"Times New Roman",Times,serif;color:#49684f;font-size:1rem;letter-spacing:1.5px}
label{color:#455849}input,select,textarea{border-color:#ccd6c3;border-radius:14px;background:#fffef8;color:#26382b;font-family:"Times New Roman",Times,serif}input:focus,select:focus,textarea:focus{border-color:#759178;box-shadow:0 0 0 4px rgba(117,145,120,.14)}
.quick button{border-color:#c5d1bc;border-radius:999px;background:#f4f5e9;color:#586d5b;font-family:"Times New Roman",Times,serif}.quick button:hover,.quick button.active{border-color:#6e8b71;color:#3f6048;background:#e8efe0;box-shadow:none}.primary{border-radius:999px;background:linear-gradient(100deg,#59785f,#789878);font-family:"Times New Roman",Times,serif;box-shadow:0 10px 22px rgba(76,111,82,.2);letter-spacing:1px}.primary:hover{filter:brightness(1.05)}.hint{border-radius:16px;background:#edf3e7;color:#687769}
.month{font-family:"Times New Roman",Times,serif;color:#49684f;font-size:1.14rem;letter-spacing:1.5px}.nav a{border-color:#c8d4c0;border-radius:50%;color:#4e7055;background:#f7f7ed}.nav a:hover{background:#e5eddf}.weekday{color:#718074}.day{border-color:#dde3d4;border-radius:16px 11px 15px 10px;background:rgba(250,249,239,.86)}.day.today{border-color:#8da489;box-shadow:inset 0 0 0 2px rgba(141,164,137,.18)}.num{color:#607062}.today .num{background:#6f8b70;color:#fff}.chip{border-color:#6d8b70;background:#e4eee1;color:#38533d;border-radius:8px}.chip.yearly{border-color:#bd816d;background:#f5e6dd;color:#744c3f}.chip.weekly{border-color:#c6a55c;background:#f5eed4;color:#6c5a2d}
.datebox{border-color:#d2dccb;border-radius:16px;background:#f4f4e7}.datebox b{color:#55745d}.datebox span,.meta,.empty{color:#728075}.event{border-color:#e1e5d8}.delete{border-color:#dbc8bd;color:#9b624f;border-radius:50%;background:#fffaf4}
@media(max-width:800px){.chip{background:#6d8b70!important}.chip.yearly{background:#bd816d!important}.chip.weekly{background:#c6a55c!important}}
"""

SCRIPT = """<script>
const form=document.querySelector('form[action="/events"]');
const dateInput=document.querySelector('#event-date');
const timeInput=document.querySelector('#event-time');
const hiddenInput=document.querySelector('#starts-at');
const localDate=(date)=>{const offset=date.getTimezoneOffset()*60000;return new Date(date-offset).toISOString().slice(0,10)};
document.querySelectorAll('[data-day]').forEach(button=>button.addEventListener('click',()=>{const date=new Date();date.setDate(date.getDate()+Number(button.dataset.day));dateInput.value=localDate(date);document.querySelectorAll('[data-day]').forEach(item=>item.classList.remove('active'));button.classList.add('active')}));
document.querySelectorAll('[data-time]').forEach(button=>button.addEventListener('click',()=>{timeInput.value=button.dataset.time;document.querySelectorAll('[data-time]').forEach(item=>item.classList.remove('active'));button.classList.add('active')}));
form.addEventListener('submit',event=>{if(!dateInput.value||!timeInput.value){event.preventDefault();alert('Choose both a date and a time for your quest.');return}hiddenInput.value=`${dateInput.value}T${timeInput.value}`});
</script>"""


def event_occurrences(event, year, month, timezone):
    original = datetime.fromisoformat(event["starts_at"])
    if original.tzinfo is None:
        original = original.replace(tzinfo=timezone)
    start = datetime(year, month, 1, tzinfo=timezone)
    end = start.replace(day=monthrange(year, month)[1], hour=23, minute=59)
    if event["recurrence"] == "none":
        return [original] if start <= original <= end else []
    if event["recurrence"] == "yearly":
        if original.month != month or year < original.year:
            return []
        return [original.replace(year=year, day=min(original.day, monthrange(year, month)[1]))]
    if end < original:
        return []
    occurrence = original
    if occurrence < start:
        occurrence += timedelta(weeks=max(0, (start.date() - occurrence.date()).days // 7))
        while occurrence < start:
            occurrence += timedelta(weeks=1)
    values = []
    while occurrence <= end:
        values.append(occurrence)
        occurrence += timedelta(weeks=1)
    return values


def page(database, timezone, year, month):
    event_map, visible = {}, []
    for event in database.events():
        for occurrence in event_occurrences(event, year, month, timezone):
            event_map.setdefault(occurrence.date(), []).append((event, occurrence))
            visible.append((occurrence, event))
    visible.sort(key=lambda item: item[0])
    today, days = datetime.now(timezone).date(), []
    for date in Calendar(firstweekday=0).itermonthdates(year, month):
        chips = "".join(f'<span class="chip {escape(event["recurrence"])}" title="{escape(event["title"])} at {occurrence:%H:%M}">{escape(event["title"])}</span>' for event, occurrence in event_map.get(date, []))
        classes = "day" + (" out" if date.month != month else "") + (" today" if date == today else "")
        days.append(f'<div class="{classes}"><span class="num">{date.day}</span>{chips}</div>')
    cards = []
    for occurrence, event in visible:
        source = event.get("source", "local")
        source_label = " · Google Calendar" if source == "google" else ""
        delete = "" if source == "google" else f'''<form method="post" action="/delete"><input type="hidden" name="id" value="{event['id']}"><button class="delete" aria-label="Delete event">✕</button></form>'''
        cards.append(f'''<article class="event"><div class="datebox"><b>{occurrence:%d}</b><span>{occurrence:%b}</span></div><div><h3>{escape(event['title'])}</h3><div class="meta">{occurrence:%A · %H:%M} · {escape(event['recurrence'])}{source_label}</div></div>{delete}</article>''')
    upcoming = "".join(cards) or '<div class="empty">No events this month — time to add a quest!</div>'
    previous = (year - 1, 12) if month == 1 else (year, month - 1)
    following = (year + 1, 1) if month == 12 else (year, month + 1)
    body = f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Event Coordinator</title><style>{STYLE}</style></head><body><main><header class="top"><div class="eyebrow">PLAYER ONE'S SCHEDULE</div><div class="status"><span class="dot"></span>BOT ONLINE</div></header><div class="layout"><aside class="panel"><h2>+ NEW QUEST</h2><form method="post" action="/events"><div class="field"><label>Event name</label><input name="title" required maxlength="100" placeholder="Gym session"></div><div class="field"><label>When</label><div class="date-time"><input id="event-date" type="date" required aria-label="Event date"><input id="event-time" type="time" required aria-label="Event time"></div><input id="starts-at" type="hidden" name="starts_at"><div class="quick"><button type="button" data-day="0">Today</button><button type="button" data-day="1">Tomorrow</button><button type="button" data-time="09:00">9 AM</button><button type="button" data-time="18:00">6 PM</button><button type="button" data-time="20:00">8 PM</button></div></div><div class="field"><label>Repeat mode</label><select name="recurrence"><option value="none">One-time quest</option><option value="weekly">Weekly power-up</option><option value="yearly">Yearly celebration</option></select></div><div class="field"><label>Notes</label><textarea name="notes" rows="3" placeholder="Anything worth remembering..."></textarea></div><button class="primary">SAVE TO CALENDAR</button></form><div class="hint"><span>⚡</span><span>Discord alerts arrive 1 day, 1 hour, and 15 minutes before every event.</span></div></aside><section><div class="panel"><div class="calendar-head"><span class="month">{month_name[month].upper()} {year}</span><nav class="nav"><a href="/?{urlencode({'year':previous[0],'month':previous[1]})}" aria-label="Previous month">‹</a><a href="/?{urlencode({'year':following[0],'month':following[1]})}" aria-label="Next month">›</a></nav></div><div class="weekdays">{''.join(f'<div class="weekday">{day}</div>' for day in ('MON','TUE','WED','THU','FRI','SAT','SUN'))}</div><div class="days">{''.join(days)}</div></div><div class="panel upcoming"><h2>THIS MONTH'S QUESTS</h2>{upcoming}</div></section></div></main>{SCRIPT}</body></html>'''
    return body.encode()


def make_handler(database, timezone):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path != "/":
                self.send_error(404); return
            params, now = parse_qs(parsed.query), datetime.now(timezone)
            try:
                year, month = int(params.get("year", [now.year])[0]), int(params.get("month", [now.month])[0])
                if not 1 <= month <= 12 or not 1970 <= year <= 2200:
                    raise ValueError
            except ValueError:
                self.send_error(400, "Invalid month"); return
            body = page(database, timezone, year, month)
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

        def form(self):
            length = int(self.headers.get("Content-Length", 0))
            return {key: values[0] for key, values in parse_qs(self.rfile.read(length).decode()).items()}

        def do_POST(self):
            try:
                values = self.form()
                if self.path == "/events":
                    database.add_event(values["title"], datetime.fromisoformat(values["starts_at"]).replace(tzinfo=timezone), values.get("recurrence", "none"), values.get("notes", ""))
                elif self.path == "/delete":
                    database.delete_event(int(values["id"]))
                else:
                    self.send_error(404); return
                self.send_response(303); self.send_header("Location", "/"); self.end_headers()
            except (KeyError, ValueError) as error:
                self.send_error(400, str(error))

        def log_message(self, *_):
            return
    return Handler


def start_web(database, timezone, host, port):
    server = ThreadingHTTPServer((host, port), make_handler(database, timezone))
    Thread(target=server.serve_forever, daemon=True, name="calendar-web").start()
    return server
