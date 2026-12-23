"""Build every page of the church site into _site/.

    python3 scripts/build_all.py            # full build (needs internet)
    python3 scripts/build_all.py --offline  # use saved data only

Pages: /watch/ (videos + full archive), /season/ (Christmas → 31st Night → New Year …),
/news/ (announcements from the Google Sheet), /verse/ (daily verse, English + Twi),
/weekly/ (ready-to-share WhatsApp graphic), / (index of all tools).
"""
import csv, datetime as dt, io, json, re, shutil, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, CONFIG, load_json, save_json, update_archive, dedupe, fetch, speaker_name
import calendar_sync, reading_plan
from xml.sax.saxutils import escape as xesc
from email.utils import format_datetime

OFFLINE = "--offline" in sys.argv
SITE = ROOT / "_site"
TPL = ROOT / "templates"
TZ = ZoneInfo(CONFIG["timezone"])
NOW = dt.datetime.now(TZ)


BASE = "/" + CONFIG["site_url"].split("/", 3)[3].strip("/") + "/" if CONFIG["site_url"].count("/") > 2 else "/"
PWA_HEAD = (f'<link rel="manifest" href="{BASE}manifest.webmanifest"><meta name="theme-color" content="#0B1F4D">'
            f'<link rel="apple-touch-icon" href="{BASE}icons/icon-192.png"><link rel="icon" href="{BASE}icons/icon-192.png">'
            f'<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="VA Central">'
            f'<script>if("serviceWorker" in navigator&&location.protocol==="https:")navigator.serviceWorker.register("{BASE}sw.js")</script>')

# Visitor counts (GoatCounter: no cookies, no personal data). The hub is shown in ChMeetings as three
# cards (?part=top|sermon|events): only the top card counts as a visit, but clicks count on all of them.
GC = CONFIG.get("goatcounter", "")
GC_HEAD = "" if not GC else (
    '<script>(function(){var q=new URLSearchParams(location.search),part=q.get("part")||"";'
    'window.goatcounter={allow_frame:true,no_onload:part&&part!=="top",'
    'path:function(p){return location.pathname}};'
    'function ev(name){var g=window.goatcounter;if(g&&g.count)g.count({path:name,title:name,event:true})}'
    'document.addEventListener("click",function(e){var a=e.target.closest("a,button,[data-id]");if(!a)return;'
    'var h=(a.getAttribute("href")||""),t=(a.textContent||"").trim().toLowerCase(),n="";'
    'if(h.indexOf("tel:")===0)n="Call church";'
    'else if(/maps\\.google|google\\.com\\/maps|maps\\.apple|goo\\.gl\\/maps/.test(h))n="Directions (Maps)";'
    'else if(/cash\\.app|zelle/i.test(h)||t==="give"||/(^|\\s)give$/.test(t))n="Give";'
    'else if(t.indexOf("check in")>=0||t.indexOf("check-in")>=0)n="Self check-in";'
    'else if(/\\/watch\\/?(\\?|#|$)/.test(h)&&/\\/home\\//.test(location.pathname))n="SERMON - latest sermon";'
    'else if(/\\/watch\\//.test(location.pathname)&&a.matches(".bigplay,#hplay,#pwatch,#list [data-id],.lang button"))n="Play sermon video";'
    'if(n)ev(n)},true)})();</script>'
    f'<script data-goatcounter="https://{GC}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>')


def js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap">')

def render(tpl, out, **data):
    html = (TPL / tpl).read_text()
    html = html.replace("/*__BASE_CSS__*/", (TPL / "base.css").read_text()).replace("/*__BASE_JS__*/", (TPL / "base.js").read_text())
    html = html.replace("/*__EMBED_JS__*/", (TPL / "embed.js").read_text())
    if tpl in ("ministry.html", "ministries.html"):   # self-styled pages: fonts only
        html = html.replace("</head>", FONTS + "</head>", 1)
    elif tpl == "weekly-card.html":   # the share picture: church fonts, no page theme
        html = html.replace("</head>", FONTS.replace(":wght@400;500;600;700&", ":wght@400;500;600;700;800;900&") + "</head>", 1)
    elif tpl not in ("home.html",):   # premium theme on the member pages
        html = html.replace("</style>", (TPL / "theme.css").read_text() + "</style>", 1)
        html = html.replace("</head>", FONTS + "</head>", 1)
    if tpl == "home.html":   # the Today hub gets its own premium layer
        html = html.replace("</style>", (TPL / "hub-theme.css").read_text() + "</style>", 1)
        html = html.replace("</head>", FONTS + "</head>", 1)
    data.setdefault("CONFIG", CONFIG)
    for k, v in data.items():
        html = html.replace(f"/*__{k}__*/null", js(v))
    tel = "".join(ch for ch in CONFIG.get("teleconference", "") if ch.isdigit())
    html = (html.replace("__CHANNEL_ID__", CONFIG["channel_id"]).replace("__SITE__", CONFIG["site_url"])
                .replace("__TELF__", CONFIG.get("teleconference", "")).replace("__TEL__", tel))
    html = html.replace("</head>", PWA_HEAD + "</head>", 1)
    if tpl != "weekly-card.html":   # the card is a picture source, not a page people visit
        html = html.replace("</head>", GC_HEAD + "</head>", 1)
    dest = SITE / out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html)
    return dest


# ---------------------------------------------------------------- videos
def videos():
    vids = load_json("archive.json", []) if OFFLINE else update_archive()
    vids = dedupe(vids)
    return [{**{k: v[k] for k in ("id", "title", "speaker", "tag", "kind", "published", "dur", "approx") if k in v},
             "speaker": speaker_name(v.get("speaker", ""))} for v in vids]


# ---------------------------------------------------------------- announcements
def announcements():
    items = load_json("announcements.json", [])
    if not OFFLINE and CONFIG.get("announcements_csv"):
        try:
            rows = list(csv.reader(io.StringIO(fetch(CONFIG["announcements_csv"]).decode("utf-8-sig"))))
            items = []
            for r in rows[1:]:
                r = (r + [""] * 8)[:8]
                if not r[0].strip():
                    continue
                items.append({"title": r[0].strip(), "details": r[1].strip(), "from": r[2].strip(), "until": r[3].strip(),
                              "link": r[4].strip(), "button": r[5].strip() or "Learn more",
                              "pinned": r[6].strip().lower() in ("yes", "y", "true", "1", "pin"), "img": r[7].strip()})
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


# ---------------------------------------------------------------- RSS feeds (for the app's RSS Feed card)
def rss(name, title, items):
    out = [f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>',
           f"<title>{xesc(title)}</title><link>{CONFIG['site_url']}/</link><description>{xesc(title)} · {xesc(CONFIG['church'])}</description>"]
    for it in items:
        out.append("<item>" + f"<title>{xesc(it['title'])}</title><link>{xesc(it['link'])}</link><guid>{xesc(it['link'])}</guid>"
                   + f"<description>{xesc(it.get('desc', ''))}</description>"
                   + (f"<pubDate>{it['date']}</pubDate>" if it.get("date") else "")
                   + (f'<enclosure url="{xesc(it["img"])}" type="image/jpeg" length="0"/><media:thumbnail url="{xesc(it["img"])}"/><media:content url="{xesc(it["img"])}" medium="image"/>' if it.get("img") else "")
                   + "</item>")
    out.append("</channel></rss>")
    dest = SITE / "feeds" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("".join(out))


def rfc(iso):
    try:
        d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return format_datetime(d if d.tzinfo else d.replace(tzinfo=TZ))
    except Exception:
        return ""


def feeds(vids, news, evs, recaps):
    site = CONFIG["site_url"]
    rss("sermons.xml", "Latest sermons", [{"title": v["title"] + (f" · {v['speaker']}" if v.get("speaker") else ""),
        "link": f"{site}/watch/?v={v['id']}", "desc": (recaps.get(v["id"], {}).get("summary") or v.get("tag") or "Watch the full message."),
        "date": rfc(v.get("published", "")), "img": f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"} for v in vids if v["kind"] != "clip"][:15])
    rss("news.xml", "Announcements", [{"title": n["title"], "link": n["link"] or f"{site}/news/", "desc": n["details"],
        "date": rfc(n["from"] + "T00:00") if n["from"] else ""} for n in active(news, NOW.date())])
    rss("events.xml", "Coming up", [{"title": f"{dt.datetime.fromisoformat(e['start']).strftime('%a %b %-d, %-I:%M %p')} · {e['name']}",
        "link": e.get("url") or f"{site}/events/", "desc": "Teleconference " + CONFIG["teleconference"] if e.get("online") else CONFIG["address"],
        "img": e.get("img", "")} for e in evs if e["start"] >= NOW.strftime("%Y-%m-%dT%H:%M")][:12])


def ics_feeds(evs):
    """Live calendars members subscribe to once (feeds/services.ics, events.ics, daily.ics); rebuilt every run."""
    site, stamp = CONFIG["site_url"], NOW.astimezone(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    def esc_t(t): return str(t or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    def cal(name, items):
        out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//VA Central Assembly//Reminders//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
               f"X-WR-CALNAME:{esc_t(name)}", f"X-WR-TIMEZONE:{CONFIG['timezone']}", "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
               "BEGIN:VTIMEZONE", "TZID:America/New_York", "BEGIN:DAYLIGHT", "TZOFFSETFROM:-0500", "TZOFFSETTO:-0400", "TZNAME:EDT",
               "DTSTART:19700308T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU", "END:DAYLIGHT", "BEGIN:STANDARD", "TZOFFSETFROM:-0400",
               "TZOFFSETTO:-0500", "TZNAME:EST", "DTSTART:19701101T020000", "RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU", "END:STANDARD", "END:VTIMEZONE"]
        for it in items:
            out += ["BEGIN:VEVENT", f"UID:{it['uid']}@vacentral", f"DTSTAMP:{stamp}", f"DTSTART;TZID={CONFIG['timezone']}:{it['s']}",
                    f"DTEND;TZID={CONFIG['timezone']}:{it['e']}", f"SUMMARY:{esc_t(it['title'])}", f"LOCATION:{esc_t(it.get('where', ''))}",
                    f"DESCRIPTION:{esc_t(it.get('desc', ''))}", f"URL:{it.get('url', site)}"]
            if it.get("rrule"): out.append(f"RRULE:{it['rrule']}")
            for trig, msg in it.get("alarms", []):
                out += ["BEGIN:VALARM", f"TRIGGER:{trig}", "ACTION:DISPLAY", f"DESCRIPTION:{esc_t(msg)}", "END:VALARM"]
            out.append("END:VEVENT")
        out.append("END:VCALENDAR")
        (SITE / "feeds").mkdir(parents=True, exist_ok=True)
        def fold(line):   # RFC 5545: lines of at most 75 bytes, continued with a leading space
            b, parts = line.encode(), []
            while len(b) > 75:
                cut = 75 if not parts else 74
                while (b[cut] & 0xC0) == 0x80: cut -= 1
                parts.append(b[:cut].decode()); b = b[cut:]
            return "\r\n ".join(parts + [b.decode()])
        return "\r\n".join(fold(l) for l in out) + "\r\n"
    f = lambda iso: iso.replace("-", "").replace(":", "")[:13] + "00"
    svc, other = [], []
    for e in evs:
        if e["start"] < NOW.strftime("%Y-%m-%dT%H:%M"): continue
        base = {"uid": f"{f(e['start'])}-{re.sub(r'\W', '', e['name'])}", "s": f(e["start"]), "e": f(e["end"]), "title": e.get("label") or e["name"]}
        if e.get("online"):
            other.append({**base, "where": "Teleconference " + CONFIG["teleconference"], "desc": f"Call in: {CONFIG['teleconference']}",
                          "alarms": [("-PT15M", f"{base['title']} starts in 15 minutes. Call {CONFIG['teleconference']}")]})
        elif e.get("stream"):
            svc.append({**base, "where": CONFIG["address"], "desc": f"In person, or watch live: {site}/sunday/", "url": f"{site}/sunday/",
                        "alarms": [("-PT10M", f"{base['title']} begins in 10 minutes. Join in person or live in the app")]})
        else:
            other.append({**base, "where": e.get("where") or CONFIG["address"], "desc": f"{site}/events/", "url": e.get("url") or f"{site}/events/",
                          "alarms": [("-P1D", f"Tomorrow: {base['title']}"), ("-PT1H", f"{base['title']} starts in 1 hour")]})
    first = (NOW.date() + dt.timedelta(days=1)).strftime("%Y%m%d")
    daily = [{"uid": "daily-bread", "s": first + "T063000", "e": first + "T064000", "title": "Daily Bread 🍞", "rrule": "FREQ=DAILY",
              "desc": f"Five minutes with God: {site}/daily/", "url": f"{site}/daily/", "alarms": [("PT0M", "Time for your Daily Bread 🍞")]}]
    for fn, name, items in (("services.ics", "VA Central · Sunday services", svc), ("events.ics", "VA Central · Events & prayer meetings", other),
                            ("daily.ics", "VA Central · Daily Bread", daily)):
        (SITE / "feeds").mkdir(parents=True, exist_ok=True)
        (SITE / "feeds" / fn).write_text(cal(name, items))
    return {"services": len(svc), "events": len(other)}


def pwa():
    (SITE / "manifest.webmanifest").write_text(json.dumps({
        "name": CONFIG["church"], "short_name": "VA Central", "start_url": BASE + "home/", "scope": BASE, "display": "standalone",
        "background_color": "#0B1F4D", "theme_color": "#0B1F4D", "description": "Live services, sermons, events and daily Bible reading.",
        "icons": [{"src": BASE + "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": BASE + "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}, indent=1))
    (SITE / "sw.js").write_text((TPL / "sw.js").read_text().replace("__BUILD__", NOW.strftime("%Y%m%d%H%M")))
    shutil.copytree(ROOT / "static", SITE, dirs_exist_ok=True)



def kjv(ref):
    """'Isaiah 58:6-7' -> KJV text from static/bible/kjv (empty if the reference can't be read)."""
    books = json.loads((ROOT / "static" / "bible" / "kjv" / "books.json").read_text())
    m = re.match(r"\s*(.+?)\s+(\d+):(\d+)(?:\s*[-–]\s*(\d+))?\s*$", ref or "")
    if not m: return ""
    name = m[1].lower().replace("psalm ", "psalms ").strip()
    code = next((b[0] for b in books if b[1].lower() in (name, name.rstrip("s")) or b[1].lower() == name + "s" or b[0].lower() == name), None)
    if not code: return ""
    ch = json.loads((ROOT / "static" / "bible" / "kjv" / f"{code}.json").read_text())
    c, a = int(m[2]), int(m[3]); b = int(m[4] or a)
    try: return " ".join(ch[c-1][v-1] for v in range(a, b+1))
    except IndexError: return ""


def bible(ref):
    """'1 Peter 5:6' -> {ref, kjv, twi, twiRef} from the Bibles in static/bible (empty texts if the reference can't be read)."""
    out = {"ref": ref, "kjv": kjv(ref), "twi": "", "twiRef": ref}
    m = re.match(r"\s*(.+?)\s+(\d+):(\d+)(?:\s*[-–]\s*(\d+))?\s*$", ref or "")
    if not m: return out
    books = json.loads((ROOT / "static" / "bible" / "kjv" / "books.json").read_text())
    name = m[1].lower().replace("psalm ", "psalms ").strip()
    code = next((b[0] for b in books if b[1].lower() in (name, name.rstrip("s")) or b[1].lower() == name + "s" or b[0].lower() == name), None)
    tw = ROOT / "static" / "bible" / "twi" / f"{code}.json"
    if not code or not tw.exists(): return out
    ch = json.loads(tw.read_text(encoding="utf-8")); c, a = int(m[2]), int(m[3]); b = int(m[4] or a)
    try: out["twi"] = " ".join(ch[c-1][v-1] for v in range(a, b+1))
    except IndexError: return out
    tb = {x[0]: x[1] for x in json.loads((ROOT / "static" / "bible" / "twi" / "books.json").read_text(encoding="utf-8"))}
    out["twiRef"] = f"{tb.get(code, m[1])} {c}:{a}" + (f"-{b}" if b != a else "")
    return out


def fast_info():
    f = dict(CONFIG.get("fast") or {})
    f.pop("_how", None)
    f["verses"] = [{"ref": r, "text": kjv(r)} for r in f.get("verses", [])]
    bad = [v["ref"] for v in f["verses"] if not v["text"]]
    if bad: print("fast: could not read verses:", bad)
    return f


def ministries():
    """config "ministries" -> page data: KJV text for each week's verse, the ministry's own videos from the
    YouTube archive, and (when config "ministries_csv" is set) each leader's own weekly entry from a Google Sheet.
    Sheet columns: ministry (slug, e.g. music), from (YYYY-MM-DD), label, title, text, verse ref, list (one item per
    line, "Song | note | key"). The newest row whose date has come wins; otherwise the built-in weekly rotation shows."""
    own = load_json("ministries_own.json", [])
    if not OFFLINE and CONFIG.get("ministries_csv"):
        try:
            rows = list(csv.reader(io.StringIO(fetch(CONFIG["ministries_csv"]).decode("utf-8-sig"))))
            own = [dict(zip(("slug", "from", "label", "title", "text", "ref", "list"), [c.strip() for c in (r + [""] * 7)[:7]]))
                   for r in rows[1:] if r and r[0].strip()]
            save_json("ministries_own.json", own)
        except Exception as ex:
            print("ministries sheet error (using saved copy):", ex)
    today = dt.datetime.now(TZ).date().isoformat()
    arch = sorted(load_json("archive.json", []), key=lambda v: v.get("published") or "", reverse=True)
    out = []
    for m in CONFIG.get("ministries", []):
        m = json.loads(json.dumps(m))
        f = m["feature"]
        if f["kind"] == "memory":
            f["weeks"] = [{"ref": r, "q": q, "text": kjv(r)} for r, q in f["weeks"]]
        elif f["kind"] == "hymn":
            f["weeks"] = [{"title": t, "by": b, "ref": r, "text": kjv(r)} for t, b, r in f["weeks"]]
        else:
            f["weeks"] = [{"title": t, "ref": r, "text": kjv(r)} for t, r in f["weeks"]]
        bad = [w["ref"] for w in f["weeks"] if not w["text"]]
        if bad: print(f"ministry {m['slug']}: could not read verses:", bad)
        pat, seen, vids = re.compile(m.get("videos") or "^$", re.I), set(), []
        for v in arch:
            t = v["title"]
            if pat.search(t) and not (m["slug"] in ("men", "brothers") and re.search("women", t, re.I)) and t.lower() not in seen:
                seen.add(t.lower()); vids.append({"id": v["id"], "title": re.sub(r"^[^\w“\"']+", "", t)})
        m["vids"] = vids[:6]
        mine = sorted((o for o in own if o["slug"].lower() == m["slug"] and (o["from"] or "") <= today), key=lambda o: o["from"] or "")
        m["own"] = mine[-1] if mine else None
        if m["own"] and m["own"]["ref"]:
            m["own"]["verse"] = kjv(m["own"]["ref"])
        out.append(m)
    return out

# ---------------------------------------------------------------- main
def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    evs = calendar_sync.events(OFFLINE)
    CONFIG["weekly"] = calendar_sync.weekly(evs)  # the ChMeetings calendar decides meeting times
    vids = videos()
    news = announcements()
    recaps = load_json("recaps.json", {})
    verses = load_json("verses.json", [])
    season = load_json("season.json", {})
    plan = reading_plan.plans()
    latest = [{"id": v["id"], "title": v["title"], "speaker": v.get("speaker", ""), "recap": v["id"] in recaps,
               "date": dt.datetime.fromisoformat(v["published"].replace("Z", "+00:00")).astimezone(TZ).strftime("%b %-d") if v.get("published") and not v.get("approx") else ""}
              for v in vids if v["kind"] != "clip"][:3]
    def friendly(e):  # "Sunday International Service" -> "First Service" + "International (English)" from config.json
        d = (dt.date.fromisoformat(e["start"][:10]).weekday() + 1) % 7
        w = next((w for w in CONFIG["weekly"] if w["day"] == d and w["start"] == e["start"][11:]), {})
        return {"label": w.get("name", e["name"]), "sub": w.get("sub", "")}
    lite = [{**{k: e[k] for k in ("start", "end", "name", "where", "online", "kind", "stream", "url")}, **friendly(e)} for e in evs]
    render("home.html", "home/index.html", EVENTS=lite, LATEST=latest, VERSES=verses, NEWS=news,
           SEASON={"phases": [{"id": p["id"], "from": p["from"], "until": p["until"]} for p in season.get("phases", [])]},
           PLANINFO={"start": plan["start"], "names": plan["names"], "days": plan["days"]})
    render("events.html", "events/index.html", EVENTS=[{**e, "img": e.get("img", "")} for e in lite])
    render("plan.html", "plan/index.html", PLAN=plan)
    render("watch.html", "watch/index.html", VIDEOS=vids, RECAPS=recaps)
    render("news.html", "news/index.html", NEWS=news)
    past = [{**{k: e[k] for k in ("start", "end", "name", "where", "online", "kind", "stream", "url")}, **friendly(e)}
            for e in calendar_sync.recent(evs, dt.datetime.now(TZ).date())]
    render("thisweek.html", "thisweek/index.html", EVENTS=past + lite)
    render("special.html", "special/index.html", EVENTS=lite, FAST=fast_info(), SEASON=load_json("season.json", {}))
    mins = ministries()
    short = [{**{k: m[k] for k in ("slug", "name", "motto", "accent", "deep", "art")},
              "photo": (m["leaders"] or [{}])[0].get("photo", ""), "pos": (m["leaders"] or [{}])[0].get("pos", "")} for m in mins]
    for m in mins:
        render("ministry.html", f"ministry/{m['slug']}/index.html", M=m, EVENTS=lite, ALLM=short)
        p = SITE / "ministry" / m["slug"] / "index.html"
        p.write_text(p.read_text().replace("__MNAME__", m["name"]))
    render("ministries.html", "ministry/index.html", ALLM=short)
    render("season.html", "season/index.html", SEASON=load_json("season.json", {}))
    render("verse.html", "verse/index.html", VERSES=verses)
    render("map.html", "map/index.html")
    render("daily.html", "daily/index.html", VERSES=verses,
           PLAN={"start": plan["start"], "names": plan["names"], "plans": {k: [d["r"] for d in v] for k, v in plan["plans"].items()}})
    sd = load_json("sunday.json", {})
    sermon = next((v for v in vids if v["kind"] not in ("clip", "convention") and v.get("speaker")), None)
    late = None
    if sermon:
        when = dt.datetime.fromisoformat(sermon["published"].replace("Z", "+00:00")).astimezone(TZ) if sermon.get("published") else None
        late = {"id": sermon["id"], "title": sermon["title"], "speaker": sermon.get("speaker", ""), "recap": recaps.get(sermon["id"]),
                "when": when.strftime("%b %-d") if when else "", "date": when.strftime("%Y-%m-%d") if when else ""}
    render("sunday.html", "sunday/index.html", LATEST=late,
           SUNDAY={"date": sd.get("date", ""), "theme": sd.get("theme", ""), "scriptures": [bible(r) for r in sd.get("scriptures", [])]})
    render("reminders.html", "reminders/index.html")
    render("guide.html", "guide/index.html")
    quizzes, when = load_json("quizzes.json", {}), {v["id"]: v for v in vids}
    qlist = sorted(([vid, q] for vid, q in quizzes.items() if vid in when), key=lambda x: when[x[0]].get("published") or "", reverse=True)
    render("quiz.html", "quiz/index.html", QUIZZES=[{"id": vid, "title": when[vid]["title"], "speaker": when[vid].get("speaker", ""),
           "when": dt.datetime.fromisoformat(when[vid]["published"].replace("Z", "+00:00")).astimezone(TZ).strftime("%b %-d") if when[vid].get("published") and not when[vid].get("approx") else "",
           "questions": q["questions"]} for vid, q in qlist])
    fund = {k: v for k, v in CONFIG.get("building_fund", {}).items() if k != "_how"}
    if fund.get("verse"): fund["verse"] = {"ref": fund["verse"], "text": kjv(fund["verse"])}
    render("building.html", "building/index.html", FUND=fund)
    render("pushkit.html", "staff/notifications/index.html", EVENTS=lite, LATEST=late)
    render("bible.html", "bible/index.html", BOOKS=json.loads((ROOT / "static" / "bible" / "kjv" / "books.json").read_text()),
       TWI_BOOKS=json.loads((ROOT / "static" / "bible" / "twi" / "books.json").read_text(encoding="utf-8")))
    weekly(news, vids)
    render("index.html", "index.html", STATS={"videos": len(vids), "built": NOW.strftime("%b %-d, %Y %-I:%M %p ET")})
    feeds(vids, news, evs, recaps)
    ics_feeds(lite)
    pwa()
    (SITE / ".nojekyll").touch()
    print(f"built _site: {len(vids)} videos, {len(news)} announcements, {len(evs)} calendar events")


if __name__ == "__main__":
    main()
