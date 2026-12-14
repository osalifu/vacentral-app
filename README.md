# VA Central Assembly — church app pages

Custom pages for the church's ChMeetings app, rebuilt automatically every 30 minutes and
published at https://osalifu.github.io/vacentral-app/

| Page | What it does | Where its content comes from |
|---|---|---|
| `/watch/` | Live services, every sermon since 2020, clips viewer, search, preachers, sermon notes | YouTube channel (RSS feed + `data/archive.json`) |
| `/season/` | Christmas → 31st Night → New Year; switches by date | `data/season.json` |
| `/news/` | Announcements that expire on their own + this week's schedule | Google Sheet "VA Central app – Announcements (edit me)" |
| `/verse/` | Verse of the day (KJV) with Twi link, verse picture, streak | `data/verses.json` |
| `/home/` | Today hub: live countdown, call-in, coming up, latest message, verse, news, plan, quick actions (`?embed=1` for an app card) | ChMeetings calendar + the sources below |
| `/events/` | Events with call in, directions, add to calendar | ChMeetings public calendar |
| `/plan/` | 2027 Bible reading plans with in-app reader and streaks | built in |
| `/weekly/` | Weekly WhatsApp picture + message | `config.json` + announcements + latest sermon |

## Everyday editing
- **Announcements:** edit the Google Sheet. Rows show between their "Show from" and "Show until" dates.
- **Meeting times:** edit them in the ChMeetings calendar; the site follows within 30 minutes. `config.json` keeps friendly names, which services stream, and one-off `special` events not on the calendar.
- **Seasonal pages:** `data/season.json`. A pastor's message shows only when `"approved": true`.

## Scripts
- `scripts/build_all.py` — builds every page into `_site/` (`--offline` uses saved data).
- `scripts/recaps.py` — sermon notes with Claude (needs the `ANTHROPIC_API_KEY` repository secret).
- `scripts/seed_archive.py`, `scripts/make_verses.py` — one-off data setup.

![preview](preview/preview-all-tools.png)

## Admin guide
See [docs/admin-guide.pdf](docs/admin-guide.pdf) (regenerate with `python3 docs/make_admin_guide.py`).
