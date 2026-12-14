"""Build every page of the church site into _site/.

    python3 scripts/build_all.py            # full build (needs internet)
    python3 scripts/build_all.py --offline  # use saved data only

Pages: /watch/ (videos + full archive), /season/ (Christmas → 31st Night → New Year …),
/news/ (announcements from the Google Sheet), /verse/ (daily verse, English + Twi),
/weekly/ (ready-to-share WhatsApp graphic), / (index of all tools).
"""
import csv, datetime as dt, io, json, shutil, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, CONFIG, load_json, save_json, update_archive, dedupe, fetch

OFFLINE = "--offline" in sys.argv
SITE = ROOT / "_site"
TPL = ROOT / "templates"
TZ = ZoneInfo(CONFIG["timezone"])
NOW = dt.datetime.now(TZ)


def js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def render(tpl, out, **data):
    html = (TPL / tpl).read_text()
    html = html.replace("/*__BASE_CSS__*/", (TPL / "base.css").read_text()).replace("/*__BASE_JS__*/", (TPL / "base.js").read_text())
    data.setdefault("CONFIG", CONFIG)
    for k, v in data.items():
        html = html.replace(f"/*__{k}__*/null", js(v))
    html = html.replace("__CHANNEL_ID__", CONFIG["channel_id"]).replace("__SITE__", CONFIG["site_url"])
    dest = SITE / out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html)
    return dest


# ---------------------------------------------------------------- videos
def videos():
    vids = load_json("archive.json", []) if OFFLINE else update_archive()
    vids = dedupe(vids)
    return [{k: v[k] for k in ("id", "title", "speaker", "tag", "kind", "published", "dur", "approx") if k in v} for v in vids]


# ---------------------------------------------------------------- announcements
def announcements():
    items = load_json("announcements.json", [])
    if not OFFLINE and CONFIG.get("announcements_csv"):
        try:
            rows = list(csv.reader(io.StringIO(fetch(CONFIG["announcements_csv"]).decode("utf-8-sig"))))
            items = []
            for r in rows[1:]:
                r = (r + [""] * 7)[:7]
                if not r[0].strip():
                    continue
                items.append({"title": r[0].strip(), "details": r[1].strip(), "from": r[2].strip(), "until": r[3].strip(),
                              "link": r[4].strip(), "button": r[5].strip() or "Learn more",
                              "pinned": r[6].strip().lower() in ("yes", "y", "true", "1", "pin")})
            save_json("announcements.json", items)
        except Exception as ex:
            print("announcements error (using saved copy):", ex)
    return items


def active(items, day):
    d = day.isoformat()
    return [i for i in items if (not i["from"] or i["from"] <= d) and (not i["until"] or d <= i["until"])]


# ---------------------------------------------------------------- weekly graphic
def find_chrome():
    for c in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome"),
              shutil.which("google-chrome-stable"), shutil.which("chromium"), shutil.which("chromium-browser")]:
        if c and Path(c).exists():
            return c


def fmt_time(hhmm):
    h, m = map(int, hhmm.split(":"))
    return dt.time(h, m).strftime("%I:%M %p").lstrip("0").replace(":00 ", " ")


def week_plan(news, vids):
    # from Sunday 2 PM the picture shows the coming week
    ref = NOW + dt.timedelta(days=1) if NOW.weekday() == 6 and NOW.hour >= 14 else NOW
    monday = (ref - dt.timedelta(days=ref.weekday())).date()
    days = []
    for i in range(7):  # Monday .. Sunday
        d = monday + dt.timedelta(days=i)
        wd = (d.weekday() + 1) % 7  # config uses 0 = Sunday
        evs = [{"sort": w["start"], "time": fmt_time(w["start"]), "name": w["name"], "where": w.get("where", "")} for w in CONFIG["weekly"] if w["day"] == wd]
        for s in CONFIG.get("special", []):
            if s["start"][:10] == d.isoformat():
                evs.append({"sort": s["start"][11:16], "time": fmt_time(s["start"][11:16]), "name": s["name"], "where": s.get("where", ""), "special": True})
        evs.sort(key=lambda e: e["sort"])
        days.append({"date": d.isoformat(), "dow": d.strftime("%a").upper(), "day": d.day, "events": evs})
    sermon = next((v for v in vids if v["kind"] != "clip"), None)
    return {"monday": monday.isoformat(), "sunday": (monday + dt.timedelta(days=6)).isoformat(),
            "range": f"{monday.strftime('%b %-d')} – {(monday + dt.timedelta(days=6)).strftime('%b %-d, %Y')}",
            "days": days, "news": [n for n in active(news, max(NOW.date(), monday)) if n["pinned"]][:2] or active(news, max(NOW.date(), monday))[:2],
            "sermon": sermon}


def whatsapp_text(plan):
    lines = [f"*This week at {CONFIG['church']}* ({plan['range']})", ""]
    for d in plan["days"]:
        for e in d["events"]:
            lines.append(f"• {d['dow'].title()} {e['time']}: {e['name']}" + (f" ({e['where']})" if e["where"] else ""))
    lines += ["", f"📞 Teleconference line: {CONFIG['teleconference']}", f"📍 {CONFIG['address']}"]
    for n in plan["news"]:
        lines += ["", f"📣 *{n['title']}*: {n['details']}"]
    if plan["sermon"]:
        lines += ["", f"▶️ Latest message: {plan['sermon']['title']}  https://youtu.be/{plan['sermon']['id']}"]
    lines += ["", f"Watch live & more: {CONFIG['site_url']}/watch/"]
    return "\n".join(lines)


def weekly(news, vids):
    plan = week_plan(news, vids)
    plan["text"] = whatsapp_text(plan)
    card = render("weekly-card.html", "weekly/card.html", PLAN=plan)
    chrome = find_chrome()
    if chrome:
        png = SITE / "weekly" / "this-week.png"
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        "--allow-file-access-from-files", "--window-size=1080,1350", "--virtual-time-budget=8000",
                        f"--screenshot={png}", card.as_uri()], check=False, capture_output=True, timeout=120)
        print("weekly graphic:", png.exists())
    render("weekly.html", "weekly/index.html", PLAN=plan)


# ---------------------------------------------------------------- main
def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    vids = videos()
    news = announcements()
    recaps = load_json("recaps.json", {})
    render("watch.html", "watch/index.html", VIDEOS=vids, RECAPS=recaps)
    render("news.html", "news/index.html", NEWS=news)
    render("season.html", "season/index.html", SEASON=load_json("season.json", {}))
    render("verse.html", "verse/index.html", VERSES=load_json("verses.json", []))
    weekly(news, vids)
    render("index.html", "index.html", STATS={"videos": len(vids), "built": NOW.strftime("%b %-d, %Y %-I:%M %p ET")})
    (SITE / ".nojekyll").touch()
    print(f"built _site: {len(vids)} videos, {len(news)} announcements")


if __name__ == "__main__":
    main()
