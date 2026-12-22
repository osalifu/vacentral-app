"""Run on the church Mac (YouTube blocks GitHub's servers): download captions of new English sermons,
save them in data/captions/ and push, so GitHub can write the sermon notes with the Claude key.

    python3 scripts/fetch_captions.py            # what the daily Mac job runs
    python3 scripts/fetch_captions.py --dry-run  # show what it would fetch, change nothing

It works in its own copy of the repository (it pulls first and pushes only data/captions and
data/recaps_skipped.json). Set up the daily job with scripts/mac/install_captions_job.sh.
"""
import argparse, datetime as dt, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, load_json, save_json
from captions import SAVED, download, old_enough, pending


def git(*args, check=True):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=check)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max", type=int, default=4)
    args = ap.parse_args()
    print(dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "checking for new sermons")
    if not args.dry_run:
        git("pull", "-q", "--rebase", "origin", "main")
    archive, recaps = load_json("archive.json", []), load_json("recaps.json", {})
    skipped = load_json("recaps_skipped.json", {})
    todo = [v for v in pending(archive, recaps, skipped) if not (SAVED / f"{v['id']}.txt").exists()]
    if not todo:
        print("nothing new")
        return
    SAVED.mkdir(exist_ok=True)
    changed = []
    for v in todo[: args.max]:
        print("sermon:", v["title"], v["id"])
        if args.dry_run:
            continue
        text = download(v["id"])
        if text == "retry":
            continue
        if text:
            (SAVED / f"{v['id']}.txt").write_text(text + "\n")
            print(f"  saved {len(text.split()):,} words")
            changed.append(v["id"])
        elif old_enough(v):
            print("  no usable captions (marked as skipped)")
            skipped[v["id"]] = "no captions"
            changed.append(v["id"])
        else:
            print("  no captions yet; YouTube may still be making them")
    if not changed:
        return
    save_json("recaps_skipped.json", skipped)
    git("add", "data/captions", "data/recaps_skipped.json")
    git("commit", "-q", "-m", f"Captions for sermon notes ({len(changed)})")
    for _ in range(3):   # the GitHub bot also commits data; rebase and try again
        if git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            print("pushed; GitHub will write the notes in a minute or two")
            return
        git("pull", "-q", "--rebase", "origin", "main")
    sys.exit("could not push")


if __name__ == "__main__":
    main()
