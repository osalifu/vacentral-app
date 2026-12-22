"""YouTube captions for sermon notes, shared by recaps.py (GitHub) and fetch_captions.py (the church Mac).

YouTube refuses caption downloads from cloud servers such as GitHub's, so the Mac downloads them,
saves the text in data/captions/<video id>.txt and pushes; GitHub then writes the notes from that file.
"""
import datetime as dt, re, shutil, subprocess, sys, tempfile
from pathlib import Path

from common import DATA

KINDS = {"english", "convention", "special"}
SAVED = DATA / "captions"


def pending(archive, recaps, skipped, days=45):
    """Sermons from the last `days` days that still need notes (English services of 30 minutes or more)."""
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).isoformat()
    return [v for v in archive if v["kind"] in KINDS and (v.get("published") or "") >= cutoff
            and v["id"] not in recaps and v["id"] not in skipped and (v.get("dur") or 3600) >= 1800]


def old_enough(v, days=3):
    """YouTube can take hours (sometimes a day or two) to make captions for a long live stream."""
    p = v.get("published") or ""
    return bool(p) and dt.datetime.fromisoformat(p.replace("Z", "+00:00")) < dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)


def saved(video_id):
    f = SAVED / f"{video_id}.txt"
    return f.read_text() if f.exists() else None


def download(video_id):
    """Plain caption text; None when the video has no usable English captions; "retry" when YouTube refused."""
    ytdlp = shutil.which("yt-dlp") or str(Path(sys.executable).parent / "yt-dlp")
    if not Path(ytdlp).exists():
        ytdlp = "/usr/local/bin/yt-dlp" if Path("/usr/local/bin/yt-dlp").exists() else "/opt/homebrew/bin/yt-dlp"
    with tempfile.TemporaryDirectory() as d:
        run = subprocess.run([ytdlp, "--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en",
                              "--sub-format", "vtt", "-o", f"{d}/%(id)s.%(ext)s", f"https://www.youtube.com/watch?v={video_id}"],
                             capture_output=True, text=True, timeout=300)
        files = sorted(Path(d).glob("*.vtt"))
        if not files:
            if run.returncode != 0:   # YouTube refused (it blocks cloud servers): try again later or from the Mac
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
