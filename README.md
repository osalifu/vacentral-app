# VA Central Assembly — Watch page

A custom video page for the church app. It reads the church's YouTube channel every 30 minutes,
sorts videos into English services, Twi services, Conventions and Clips, and goes LIVE by itself
during service times.

- `template.html` — the page design and features
- `build.py` — reads the YouTube feed and writes `index.html` + `videos.json`
- `.github/workflows/update.yml` — runs `build.py` every 30 minutes and publishes to GitHub Pages

Service times and special programs (e.g. 31st Night) are set near the top of the script in `template.html` (`WEEKLY`, `SPECIAL`).

![preview](preview/preview-watch-page.png)
