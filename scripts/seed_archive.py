"""One-off: build data/archive.json from yt-dlp flat listings of the channel's
/videos, /streams and /shorts tabs (made with --flat-playlist -J --extractor-args youtubetab:approximate_date).
    python3 scripts/seed_archive.py videos.json streams.json shorts.json
Old dates are approximate (YouTube only says "3 years ago"); those are flagged approx."""
import datetime as dt, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import entry, save_json, load_json, feed_entries

arc = {}
for f in sys.argv[1:]:
    for x in json.load(open(f)).get("entries", []):
        ts = x.get("timestamp")
        pub = dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00") if ts else ""
        e = entry(x["id"], x.get("title") or "", pub, x.get("duration"))
        if "shorts" in f and e["kind"] != "junk":
            e["kind"], e["tag"], e["speaker"] = "clip", "Clip", ""
        if pub and e["published"] == pub:
            e["approx"] = True
        arc[x["id"]] = e
for v in feed_entries():  # exact dates for the latest 15
    old = arc.get(v["id"], {})
    v["dur"] = old.get("dur") or v.get("dur")
    if old.get("kind") == "clip":
        v["kind"], v["tag"], v["speaker"] = "clip", "Clip", ""
    arc[v["id"]] = {k: val for k, val in v.items() if val is not None}
vids = sorted((v for v in arc.values() if v["kind"] != "junk"), key=lambda v: v.get("published") or "", reverse=True)
save_json("archive.json", vids)
from collections import Counter
print(len(vids), "videos", Counter(v["kind"] for v in vids), "dropped junk:", sum(1 for v in arc.values() if v["kind"] == "junk"))
