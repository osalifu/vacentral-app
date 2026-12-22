"""Sermon notes: for new English sermons, download YouTube's captions and ask Claude for
a short recap (summary, scriptures, key points, small-group questions) → data/recaps.json.

    pip install anthropic yt-dlp
    ant auth login            # or set ANTHROPIC_API_KEY (in GitHub: a repository secret)
    python3 scripts/recaps.py [--max 3] [--id VIDEO_ID]

Twi services are skipped: YouTube's automatic captions only understand English.
Cost: roughly $0.20–0.40 per sermon (a 2–3 hour service is ~30–50k tokens of captions).
"""
import argparse, datetime as dt, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import load_json, save_json

import anthropic

MODEL = "claude-opus-5-5"
KINDS = {"english", "convention", "special"}

SCHEMA = {
    "type": "object",
    "properties": {
        "found": {"type": "boolean", "description": "false if the captions contain no clear sermon"},
        "summary": {"type": "string"},
        "scriptures": {"type": "array", "items": {"type": "string"}},
        "points": {"type": "array", "items": {"type": "string"}},
        "questions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["found", "summary", "scriptures", "points", "questions"],
    "additionalProperties": False,
}

SYSTEM = """You write sermon notes for a church app (The Apostolic Church International, VA Central Assembly).
You get YouTube's automatic captions of a whole church service: worship songs, prayers, announcements,
offering and the sermon. The captions have no punctuation guarantees and contain recognition mistakes.

Find the main sermon and write notes that are faithful to what the preacher actually said:
- summary: 3-4 sentences, warm and plain, written for church members (not "the preacher said..." every line).
- scriptures: the Bible passages the preacher read or cited, as standard references like "Philippians 2:5-8"
  (full book names, KJV naming). Only include passages you are confident were cited; fix obvious caption errors.
- points: 3-5 key points, one sentence each.
- questions: 3 reflection questions suitable for a small group or personal devotion.
Never invent quotes, stories or scriptures that are not in the captions. If there is no clear sermon
(for example only worship or a prayer meeting), set found to false and leave the other fields empty."""


def captions(video_id):
    """Plain text of YouTube's English captions, or None."""
    ytdlp = shutil.which("yt-dlp") or str(Path(sys.executable).parent / "yt-dlp")
    with tempfile.TemporaryDirectory() as d:
        run = subprocess.run([ytdlp, "--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en",
                              "--sub-format", "vtt", "-o", f"{d}/%(id)s.%(ext)s", f"https://www.youtube.com/watch?v={video_id}"],
                             capture_output=True, text=True, timeout=300)
        files = sorted(Path(d).glob("*.vtt"))
        if not files:
            if run.returncode != 0:   # YouTube refused (often blocks cloud servers): try again on a later run
                print("  YouTube refused the download:", (run.stderr.strip().splitlines() or ["?"])[-1][:200])
                return "retry"
            return None
        out, last = [], ""
        for line in files[0].read_text(errors="ignore").splitlines():
            if "-->" in line or not line.strip() or line.startswith(("WEBVTT", "Kind:", "Language:")):
                continue
            line = re.sub(r"<[^>]+>", "", line).replace("&gt;", ">").replace("&amp;", "&").strip()
            if line and line != last:
                out.append(line)
                last = line
        text = " ".join(out)
        return text if len(text.split()) > 1500 else None


def recap(client, video, text):
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
        system=SYSTEM,
        messages=[{"role": "user", "content":
                   f"Video title: {video.get('raw') or video['title']}\nSpeaker (from title): {video.get('speaker') or 'unknown'}\n\n"
                   f"<captions>\n{text}\n</captions>"}],
    )
    if response.stop_reason == "refusal":
        print("  declined:", getattr(response.stop_details, "category", None))
        return None
    if response.stop_reason == "max_tokens":
        print("  output cut off; skipping")
        return None
    data = json.loads(next(b.text for b in response.content if b.type == "text"))
    u = response.usage
    print(f"  tokens in {u.input_tokens:,} out {u.output_tokens:,}")
    return data if data.get("found") else {"found": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=3, help="most sermons to process this run")
    ap.add_argument("--days", type=int, default=45, help="only sermons from the last N days")
    ap.add_argument("--id", help="process just this video id")
    args = ap.parse_args()

    recaps = load_json("recaps.json", {})
    skipped = load_json("recaps_skipped.json", {})
    archive = load_json("archive.json", [])
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)).isoformat()
    todo = [v for v in archive if (args.id and v["id"] == args.id) or
            (not args.id and v["kind"] in KINDS and (v.get("published") or "") >= cutoff
             and v["id"] not in recaps and v["id"] not in skipped and (v.get("dur") or 3600) >= 1800)]
    if not todo:
        print("no new sermons to summarize")
        return
    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN") or Path.home().joinpath(".config/anthropic").exists()):
        print("no Claude credentials (set the ANTHROPIC_API_KEY secret) — skipping sermon notes")
        return
    client = anthropic.Anthropic()
    for v in todo[: args.max]:
        print("sermon:", v["title"], v["id"])
        text = captions(v["id"])
        if text == "retry":
            continue
        if not text:
            print("  no usable captions")
            skipped[v["id"]] = "no captions"
            continue
        try:
            r = recap(client, v, text)
        except anthropic.APIStatusError as ex:
            print("  API error:", ex.status_code, ex.message)
            continue
        except anthropic.APIConnectionError as ex:
            print("  connection error:", ex)
            continue
        if r is None:
            continue
        if r.get("found"):
            recaps[v["id"]] = {k: r[k] for k in ("summary", "scriptures", "points", "questions")}
            recaps[v["id"]]["made"] = dt.date.today().isoformat()
        else:
            skipped[v["id"]] = "no sermon found"
    save_json("recaps.json", recaps)
    save_json("recaps_skipped.json", skipped)
    print(f"{len(recaps)} sermons have notes")


if __name__ == "__main__":
    main()
