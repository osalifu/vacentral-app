"""Build the VA Central "Watch" page from the church's YouTube channel feed.

Reads the channel's public RSS feed (latest 15 uploads, no API key needed),
sorts videos into English services, Twi services, Conventions and Clips,
and writes a single self-contained index.html next to this file.

Run:  python3 build.py              (downloads the feed)
      python3 build.py feed.xml     (uses a saved feed file)
"""
import json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CHANNEL_ID = "UCXl_mRm6wVpE4eYO4ELxGIg"
FEED_URL = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
HERE = Path(__file__).parent
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "m": "http://search.yahoo.com/mrss/"}

SMALL = {"a", "an", "the", "of", "in", "to", "and", "for", "on", "at", "by", "or", "is"}
KEEP = {"GOD": "God", "JESUS": "Jesus", "CHRIST": "Christ", "SNR": "Snr", "MIN.": "Min.", "VA": "VA"}


def tcase(s):
    words = s.split()
    out = []
    for i, w in enumerate(words):
        if w.upper() in KEEP:
            out.append(KEEP[w.upper()])
        elif i and w.lower() in SMALL:
            out.append(w.lower())
        else:
            out.append("-".join(p[:1].upper() + p[1:].lower() for p in w.split("-")))
    return " ".join(out)


def is_shouty(s):
    letters = [c for c in s if c.isalpha()]
    return letters and sum(c.isupper() for c in letters) / len(letters) > 0.8


def classify(title):
    """Return (kind, clean_title, speaker, tag)."""
    t = re.sub(r"\s+", " ", title).strip()
    if "#" in t or not is_shouty(t):  # short clips / reels
        clean = re.sub(r"#\S+", "", t).strip(" -·")
        return "clip", clean, "", "Clip"
    parts = [p.strip() for p in t.split("//") if p.strip()]
    speaker = next((p for p in parts if re.search(r"\b(PASTOR|ELDER|MIN|REV|DEACON|APOSTLE|PROPHET|BISHOP)\b", p)), "")
    tagp = next((p for p in parts if re.search(r"SERVICE|CONVENTION|CONFERENCE|PROGRAM|NIGHT", p)), "")
    rest = [p for p in parts if p not in (speaker, tagp)]
    up = t.upper()
    if "CONVENTION" in up or "CONFERENCE" in up:
        kind = "convention"
    elif "TWI" in up:
        kind = "twi"
    elif "FIRST SERVICE" in up or "INTERNATIONAL" in up or "ENGLISH" in up:
        kind = "english"
    else:
        kind = "special"
    if rest:
        main = rest[0]
    elif speaker:
        main = tagp or "Special message"      # speaker is shown under the title
    else:
        main = tagp + (" · Full service" if kind == "convention" else "")
    return kind, tcase(main), tcase(speaker), tcase(tagp)


def load_feed(arg):
    if arg:
        return Path(arg).read_bytes()
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read()


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    vids, seen = [], set()
    for e in root.findall("a:entry", NS):
        title = e.find("a:title", NS).text or ""
        kind, clean, speaker, tag = classify(title)
        key = (kind, clean, speaker)
        if kind != "clip" and key in seen:  # same service uploaded twice: keep the newest
            continue
        seen.add(key)
        stats = e.find("m:group/m:community/m:statistics", NS)
        vids.append({
            "id": e.find("yt:videoId", NS).text,
            "title": clean, "speaker": speaker, "tag": tag, "kind": kind,
            "published": e.find("a:published", NS).text,
            "views": int(stats.get("views", 0)) if stats is not None else 0,
        })
    vids.sort(key=lambda v: v["published"], reverse=True)
    return vids


def main():
    vids = parse(load_feed(sys.argv[1] if len(sys.argv) > 1 else None))
    tpl = (HERE / "template.html").read_text()
    html = tpl.replace("/*__VIDEOS__*/[]", json.dumps(vids, ensure_ascii=False)) \
              .replace("__CHANNEL_ID__", CHANNEL_ID)
    (HERE / "index.html").write_text(html)
    (HERE / "videos.json").write_text(json.dumps(vids, indent=1, ensure_ascii=False))
    counts = {k: sum(v["kind"] == k for v in vids) for k in ("english", "twi", "convention", "special", "clip")}
    print(f"wrote index.html with {len(vids)} videos {counts}")


if __name__ == "__main__":
    main()
