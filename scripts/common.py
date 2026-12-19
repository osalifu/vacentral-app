"""Shared helpers: config, YouTube feed, video sorting, the growing sermon archive."""
import json, re, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CONFIG = json.loads((ROOT / "config.json").read_text())
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "m": "http://search.yahoo.com/mrss/"}

SMALL = {"a", "an", "the", "of", "in", "to", "and", "for", "on", "at", "by", "or", "is"}
KEEP = {"GOD": "God", "JESUS": "Jesus", "CHRIST": "Christ", "SNR": "Snr", "MIN.": "Min.", "MIN": "Min",
        "VA": "VA", "USA": "USA", "TWI": "Twi", "II": "II", "III": "III"}


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (church-site builder)"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def load_json(name, default):
    p = DATA / name
    return json.loads(p.read_text()) if p.exists() else default


def save_json(name, obj):
    (DATA / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def tcase(s):
    out = []
    for i, w in enumerate(s.split()):
        if w.upper() in KEEP:
            out.append(KEEP[w.upper()])
        elif i and w.lower() in SMALL:
            out.append(w.lower())
        else:
            out.append("-".join(p[:1].upper() + p[1:].lower() for p in w.split("-")))
    return " ".join(out)


def is_shouty(s):
    letters = [c for c in s if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) / len(letters) > 0.8


def is_junk(t, duration):
    """Failed or test streams: a generic title and under two minutes long."""
    return duration is not None and duration < 120 and bool(re.search(r"live ?stream|converted|test", t, re.I))


def classify(title, duration=None):
    """Return (kind, clean_title, speaker, tag). kind: english | twi | convention | special | clip."""
    t = re.sub(r"\s+", " ", title or "").strip()
    if is_junk(t, duration):
        return "junk", t, "", ""
    if re.search(r"live ?stream", t, re.I) and len(t) < 80 and not re.search(r"//|\|", t):
        return "special", "Live service", "", "Live stream"
    long_video = duration is not None and duration > 900
    short = duration is not None and duration <= 180
    if short or (not long_video and ("#" in t or not is_shouty(t))):
        clean = re.sub(r"#\S+", "", t).strip(" -·|")
        return "clip", clean or "Highlight", "", "Clip"
    if not is_shouty(t):  # a long video with a normal title, e.g. "The outcome of God's remembrance"
        up = t.upper()
        kind = "convention" if re.search(r"CONVENTION|CONFERENCE|RETREAT|REVIVAL", up) else "twi" if "TWI" in up else "special"
        return kind, re.sub(r"#\S+", "", t).strip(), "", ""
    parts = [p.strip(" .:-") for p in re.split(r"//|\|", t) if p.strip(" .:-")]
    parts = [p for p in parts if not DATE_RE.fullmatch(p.strip())]
    speaker = next((p for p in parts if SPEAKER_RE.search(p) and len(p) < 60), "")
    tagp = next((p for p in parts if p != speaker and TAG_RE.search(p)), "")
    rest = [p for p in parts if p not in (speaker, tagp)]
    up = t.upper()
    if re.search(r"CONVENTION|CONFERENCE|RETREAT|REVIVAL|CRUSADE|SUMMIT|FOCUS 20|\bKIS\b|AWAKENING", up):
        kind = "convention"
    elif re.search(r"TWI|SECOND SERVICE|2ND SERVICE", up):
        kind = "twi"
    elif re.search(r"FIRST SERVICE|FRIST SERVICE|1ST SERVICE|INTERNATIONAL SERVICE|ENGLISH", up):
        kind = "english"
    else:
        kind = "special"
    if rest:
        main = rest[0]
    elif speaker:
        main = tagp or "Special message"
    else:
        main = (tagp or t) + (" · Full service" if kind == "convention" and tagp else "")
    main = re.sub(r"\s*(BY|TOPIC)\s*:.*$", "", main, flags=re.I) or main
    if len(tagp) > 32 or tagp == main:
        tagp = ""
    return kind, tcase(main.strip(" .:-")), tcase(speaker), tcase(tagp)


def speaker_name(s):
    """One spelling for the senior pastor, whatever the video title used (Snr Min., Sr. Min., Pastor ...)."""
    s = re.sub(r"[\U0001F300-\U0001FAFF]|\bI VA Central Live\b", "", s or "").strip(" |-")
    if re.search(r"sa\w*e\w*l\s+amp?ong|(pastor|min\w*|snr|sr)\.?,?\s+ampong", s, re.I) and not re.search(r"lady|joyce|elder|kennedy", s, re.I):
        return "Senior Minister Samuel Ampong"
    return s


DATE_RE = re.compile(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")
SPEAKER_RE = re.compile(r"\b(PASTOR|PST|ELDER|BROTHER|SISTER|BRO|SIS|MIN|MINISTER|REV|DEACON|DEACONESS|APOSTLE|PROPHET|PROPHETESS|BISHOP|OVERSEER|EVANG|EVANGELIST|LADY|MRS|MR|DR|SR|SNR)\b\.?", re.I)
TAG_RE = re.compile(r"SERVICE|CONVENTION|CONFERENCE|PROGRAM|NIGHT|RETREAT|REVIVAL|CRUSADE|SUMMIT|FOCUS 20|PRAYER|FASTING|DAY \d", re.I)


def title_date(t):
    """A date written in the title (m-d-yy, m/d/yyyy) → ISO date, else None."""
    m = DATE_RE.search(t or "")
    if not m:
        return None
    mo, d, y = map(int, m.groups())
    y += 2000 if y < 100 else 0
    try:
        import datetime as _dt
        return _dt.date(y, mo, d).isoformat() + "T15:00:00+00:00"
    except ValueError:
        return None


def entry(vid, title, published, duration=None):
    kind, clean, speaker, tag = classify(title, duration)
    td = title_date(title)
    if td and (not published or abs(int(td[:4]) - int(published[:4])) <= 1):
        published = td
    e = {"id": vid, "title": clean, "speaker": speaker, "tag": tag, "kind": kind, "published": published, "raw": title}
    if duration:
        e["dur"] = int(duration)
    return e


def feed_entries():
    """Latest 15 uploads from the public channel RSS feed (no API key)."""
    root = ET.fromstring(fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={CONFIG['channel_id']}"))
    out = []
    for e in root.findall("a:entry", NS):
        out.append(entry(e.find("yt:videoId", NS).text, e.find("a:title", NS).text or "", e.find("a:published", NS).text))
    return out


def update_archive():
    """Merge the newest feed items into data/archive.json, which keeps growing forever."""
    arc = {v["id"]: v for v in load_json("archive.json", [])}
    try:
        for v in feed_entries():
            old = arc.get(v["id"], {})
            if old.get("dur"):
                v["dur"] = old["dur"]
                v["kind"], v["title"], v["speaker"], v["tag"] = classify(v["raw"], old["dur"])
            arc[v["id"]] = {**old, **v}
    except Exception as ex:  # feed down: keep what we have
        print("feed error:", ex)
    vids = sorted((v for v in arc.values() if v["kind"] != "junk"), key=lambda v: v.get("published") or "", reverse=True)
    save_json("archive.json", vids)
    return vids


def dedupe(vids):
    """Hide a service uploaded twice in the same month (same title, speaker, kind): keep the newest."""
    seen, out = set(), []
    for v in vids:
        k = (v["kind"], v["title"].lower(), v["speaker"].lower(), (v.get("published") or "")[:7])
        if v["kind"] != "clip" and k in seen:
            continue
        seen.add(k)
        out.append(v)
    return out
