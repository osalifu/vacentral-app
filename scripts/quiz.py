"""Weekly Bible quiz: five questions on each sermon that has notes → data/quizzes.json.

    python3 scripts/quiz.py [--max 2] [--id VIDEO_ID]

Questions come from the sermon notes (data/recaps.json, made by scripts/recaps.py) and the KJV text of the
scriptures the preacher cited, so nothing is asked that the sermon didn't say. No captions needed.
Cost: about $0.02 per quiz.
"""
import argparse, datetime as dt, json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import load_json, save_json

import anthropic

MODEL = "claude-opus-5-5"

SCHEMA = {
    "type": "object",
    "properties": {
        "questions": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "q": {"type": "string"},
                "options": {"type": "array", "items": {"type": "string"}},
                "answer": {"type": "integer", "description": "index of the correct option, 0-3"},
                "why": {"type": "string"},
                "ref": {"type": "string", "description": "a Bible reference if the question is about a verse, else empty"},
            },
            "required": ["q", "options", "answer", "why", "ref"],
            "additionalProperties": False,
        }},
    },
    "required": ["questions"],
    "additionalProperties": False,
}

SYSTEM = """You write a short weekly Bible quiz for a church app (The Apostolic Church International, VA Central Assembly).
You get the notes of last Sunday's sermon and the KJV text of the scriptures it cited.

Write exactly 5 multiple-choice questions:
- 3 about the sermon's message and key points, 2 about the cited scriptures (KJV wording, who/what/where).
- Each has exactly 4 short options; one is clearly correct from the notes or the verse text. The others are plausible but wrong.
  Vary where the correct option sits.
- "why": one warm sentence explaining the answer, pointing back to the sermon or the verse.
- "ref": the Bible reference for scripture questions, empty otherwise.
- Plain, friendly English suitable for teenagers and adults. No trick questions, nothing that needs outside knowledge,
  nothing the notes or verses don't support. Never put words in the preacher's mouth."""


def scripture_texts(refs):
    from build_all import kjv   # same KJV lookup the pages use
    return [(r, kjv(r)) for r in refs if kjv(r)]


def make(client, title, recap):
    verses = scripture_texts(recap.get("scriptures", []))
    notes = (f"Sermon: {title}\n\nSummary: {recap['summary']}\n\nKey points:\n" + "\n".join(f"- {p}" for p in recap["points"])
             + "\n\nScriptures cited (KJV):\n" + "\n".join(f"{r}: {t}" for r, t in verses))
    response = client.beta.messages.create(
        model=MODEL, max_tokens=8000,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        system=SYSTEM,
        messages=[{"role": "user", "content": f"<notes>\n{notes}\n</notes>"}],
    )
    if response.stop_reason in ("refusal", "max_tokens"):
        print("  stopped:", response.stop_reason)
        return None
    qs = json.loads(next(b.text for b in response.content if b.type == "text"))["questions"]
    good = [q for q in qs if len(q["options"]) == 4 and 0 <= q["answer"] < 4]
    return good[:5] if len(good) >= 5 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=2)
    ap.add_argument("--id")
    args = ap.parse_args()
    recaps, quizzes = load_json("recaps.json", {}), load_json("quizzes.json", {})
    titles = {v["id"]: v["title"] for v in load_json("archive.json", [])}
    todo = [i for i in recaps if i not in quizzes and (not args.id or i == args.id)]
    todo.sort(key=lambda i: recaps[i].get("made", ""), reverse=True)   # newest sermon first
    if not todo:
        print("every sermon with notes has a quiz")
        return
    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN") or Path.home().joinpath(".config/anthropic").exists()):
        print("no Claude credentials — skipping the quiz")
        return
    client = anthropic.Anthropic()
    for vid in todo[: args.max]:
        print("quiz:", titles.get(vid, vid))
        try:
            qs = make(client, titles.get(vid, ""), recaps[vid])
        except (anthropic.APIStatusError, anthropic.APIConnectionError) as ex:
            print("  API error:", ex)
            continue
        if qs:
            quizzes[vid] = {"made": dt.date.today().isoformat(), "questions": qs}
    save_json("quizzes.json", quizzes)
    print(f"{len(quizzes)} quizzes")


if __name__ == "__main__":
    main()
