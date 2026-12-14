# VA Central Assembly — church app pages

Custom pages for the church's ChMeetings app, rebuilt automatically every 30 minutes and
published at https://osalifu.github.io/vacentral-app/

| Page | What it does | Where its content comes from |
|---|---|---|
| `/watch/` | Live services, every sermon since 2020, clips viewer, search, preachers, sermon notes | YouTube channel (RSS feed + `data/archive.json`) |
| `/season/` | Christmas → 31st Night → New Year; switches by date | `data/season.json` |
| `/news/` | Announcements that expire on their own + this week's schedule | Google Sheet "VA Central app – Announcements (edit me)" |
| `/verse/` | Verse of the day (KJV) with Twi link, verse picture, streak | `data/verses.json` |
| `/weekly/` | Weekly WhatsApp picture + message | `config.json` + announcements + latest sermon |

## Everyday editing
- **Announcements:** edit the Google Sheet. Rows show between their "Show from" and "Show until" dates.
- **Service times / special programs:** `config.json` (`weekly`, `special`).
- **Seasonal pages:** `data/season.json`. A pastor's message shows only when `"approved": true`.

## Scripts
- `scripts/build_all.py` — builds every page into `_site/` (`--offline` uses saved data).
- `scripts/recaps.py` — sermon notes with Claude (needs the `ANTHROPIC_API_KEY` repository secret).
- `scripts/seed_archive.py`, `scripts/make_verses.py` — one-off data setup.

![preview](preview/preview-all-tools.png)

## Admin guide
See [docs/admin-guide.pdf](docs/admin-guide.pdf) (regenerate with `python3 docs/make_admin_guide.py`).
