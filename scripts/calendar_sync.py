"""Read the church calendar from ChMeetings' public events feed.

The calendar in ChMeetings is the single source of truth for meeting times: change a meeting there and
every page (Watch countdown, Events, Today, News "This week", the WhatsApp picture) follows on the next build.

events()      -> dated events for the next ~60 days (saved to data/events.json as a fallback)
recent(evs)   -> meetings already past this week (the feed drops them)
weekly(evs)   -> the repeating weekly pattern in the config.json "weekly" format
"""
import datetime as dt, json, re
from common import CONFIG, fetch, load_json, save_json

API = "https://api.chmeetings.com/Member/Event/GetPublicEventsPage?churchId={cid}&calendars=&days=60"
EVENT_PAGE = "https://vaapoc.chmeetings.com/events/{sid}"
CHURCH_ID = "D19D7B29DFDB7F59"


def _time(s):
    """'7 PM', '10:20 PM', '11:59 PM' -> '19:00', '22:20', '23:59'."""
    m = re.match(r"\s*(\d{1,2})(?::(\d{2}))?\s*([AP])M", s or "", re.I)
    if not m:
        return None
    h, mi = int(m.group(1)) % 12, int(m.group(2) or 0)
    if m.group(3).upper() == "P":
        h += 12
    return f"{h:02d}:{mi:02d}"


def _clean(name):
    online = bool(re.search(r"\(online\)", name, re.I))
    return re.sub(r"\s*\(online\)\s*", " ", name, flags=re.I).strip(), online


def _kind(name):
    n = name.lower()
    if "service" in n and "sunday" in n:
        return "service"
    if "prayer" in n:
        return "prayer"
    if "bible" in n:
        return "bible"
    if "movement" in n or "network" in n or "youth" in n or "children" in n:
        return "fellowship"
    return "event"


def events(offline=False):
    saved = load_json("events.json", [])
    if offline:
        return saved
    try:
        raw = json.loads(fetch(API.format(cid=CHURCH_ID)))
        model = raw["ResultData"]["Model"]
    except Exception as ex:  # feed down: keep the last good copy
        print("calendar error (using saved copy):", ex)
        return saved
    out = []
    for e in model:
        start, end = _time(e.get("StartTimeString")), _time(e.get("EndTimeString"))
        if e.get("IsAllDayEvent"):
            start, end = "00:00", "23:59"
        if not start:
            continue
        name, online = _clean(e.get("Name") or e.get("EventName") or "Event")
        d0, d1 = e["Date"][:10], (e.get("EndDate") or e["Date"])[:10]
        out.append({"start": f"{d0}T{start}", "end": f"{d1}T{end or start}", "name": name,
                    "where": "Teleconference" if online else "In person", "online": online,
                    "kind": _kind(name), "stream": _kind(name) == "service",
                    "img": e.get("ImageUrl") or "", "url": EVENT_PAGE.format(sid=e.get("ScrambledScheduleId", "")),
                    "checkin": bool(e.get("IsSelfCheckInEnabled"))})
    out.sort(key=lambda x: x["start"])
    if out:
        save_json("events.json", out)
    print(f"calendar: {len(out)} events")
    return out or saved



def recent(evs, today, days=8):
    """Meetings that already happened in the last `days` days.

    The ChMeetings feed only lists meetings still to come, so without this the This Week page loses
    each day's meetings once the day is over. We keep our own short history in data/events_recent.json
    (the build saves data/ back to GitHub) and return the past ones that are no longer in the feed.
    """
    cutoff = (today - dt.timedelta(days=days)).isoformat()
    key = lambda e: (e["start"], e["name"])
    keep = {key(e): e for e in load_json("events_recent.json", [])}
    keep.update({key(e): e for e in evs if e["start"][:10] <= today.isoformat()})
    hist = sorted((e for e in keep.values() if e["start"][:10] >= cutoff), key=lambda e: e["start"])
    save_json("events_recent.json", hist)
    now_keys = {key(e) for e in evs}
    return [e for e in hist if key(e) not in now_keys]

def _match(cal_name, day, conf):
    """Find the config.json entry for the same meeting, to keep its friendlier name and subtitle."""
    words = {w for w in re.findall(r"[a-z']+", cal_name.lower()) if w not in {"meeting", "service", "the", "online"}}
    best, score = None, 0
    for c in conf:
        if c["day"] != day:
            continue
        s = len(words & set(re.findall(r"[a-z']+", (c["name"] + " " + c.get("sub", "")).lower())))
        if s > score:
            best, score = c, s
    return best


def weekly(evs):
    """One week of the calendar's repeating pattern, in config.json 'weekly' format."""
    if not evs:
        return CONFIG["weekly"]
    first = dt.date.fromisoformat(evs[0]["start"][:10])
    seen, out = set(), []
    for e in evs:
        d = dt.date.fromisoformat(e["start"][:10])
        if (d - first).days >= 7:
            break
        day = (d.weekday() + 1) % 7  # 0 = Sunday
        key = (day, e["start"][11:], e["name"])
        if key in seen:
            continue
        seen.add(key)
        c = _match(e["name"], day, CONFIG["weekly"]) or {}
        out.append({"day": day, "start": e["start"][11:], "end": e["end"][11:], "name": c.get("name", e["name"]),
                    "sub": c.get("sub", ""), "where": c.get("where", e["where"]),
                    "stream": c.get("stream", e["stream"]), "kind": e["kind"]})
    out.sort(key=lambda w: (w["day"], w["start"]))
    return out


if __name__ == "__main__":
    for w in weekly(events()):
        print(w)
