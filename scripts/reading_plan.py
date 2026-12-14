"""Bible reading plans for the church (2027).

bible : the whole Bible in 365 days, in order (about 3-4 chapters a day)
nt    : the New Testament, one chapter every weekday (260 chapters; weekends are catch-up days)
"""
import datetime as dt

BOOKS = [("Genesis", "GEN", 50), ("Exodus", "EXO", 40), ("Leviticus", "LEV", 27), ("Numbers", "NUM", 36), ("Deuteronomy", "DEU", 34),
    ("Joshua", "JOS", 24), ("Judges", "JDG", 21), ("Ruth", "RUT", 4), ("1 Samuel", "1SA", 31), ("2 Samuel", "2SA", 24), ("1 Kings", "1KI", 22),
    ("2 Kings", "2KI", 25), ("1 Chronicles", "1CH", 29), ("2 Chronicles", "2CH", 36), ("Ezra", "EZR", 10), ("Nehemiah", "NEH", 13),
    ("Esther", "EST", 10), ("Job", "JOB", 42), ("Psalms", "PSA", 150), ("Proverbs", "PRO", 31), ("Ecclesiastes", "ECC", 12),
    ("Song of Solomon", "SNG", 8), ("Isaiah", "ISA", 66), ("Jeremiah", "JER", 52), ("Lamentations", "LAM", 5), ("Ezekiel", "EZK", 48),
    ("Daniel", "DAN", 12), ("Hosea", "HOS", 14), ("Joel", "JOL", 3), ("Amos", "AMO", 9), ("Obadiah", "OBA", 1), ("Jonah", "JON", 4),
    ("Micah", "MIC", 7), ("Nahum", "NAM", 3), ("Habakkuk", "HAB", 3), ("Zephaniah", "ZEP", 3), ("Haggai", "HAG", 2), ("Zechariah", "ZEC", 14),
    ("Malachi", "MAL", 4), ("Matthew", "MAT", 28), ("Mark", "MRK", 16), ("Luke", "LUK", 24), ("John", "JHN", 21), ("Acts", "ACT", 28),
    ("Romans", "ROM", 16), ("1 Corinthians", "1CO", 16), ("2 Corinthians", "2CO", 13), ("Galatians", "GAL", 6), ("Ephesians", "EPH", 6),
    ("Philippians", "PHP", 4), ("Colossians", "COL", 4), ("1 Thessalonians", "1TH", 5), ("2 Thessalonians", "2TH", 3), ("1 Timothy", "1TI", 6),
    ("2 Timothy", "2TI", 4), ("Titus", "TIT", 3), ("Philemon", "PHM", 1), ("Hebrews", "HEB", 13), ("James", "JAS", 5), ("1 Peter", "1PE", 5),
    ("2 Peter", "2PE", 3), ("1 John", "1JN", 5), ("2 John", "2JN", 1), ("3 John", "3JN", 1), ("Jude", "JUD", 1), ("Revelation", "REV", 22)]
START = "2027-01-01"


def chapters(books):
    return [(name, code, c) for name, code, n in books for c in range(1, n + 1)]


def label(chs):
    """[('Genesis','GEN',1),('Genesis','GEN',2),('Exodus','EXO',1)] -> 'Genesis 1–2 · Exodus 1'."""
    parts, i = [], 0
    while i < len(chs):
        j = i
        while j + 1 < len(chs) and chs[j + 1][0] == chs[i][0]:
            j += 1
        parts.append(f"{chs[i][0]} {chs[i][2]}" + (f"–{chs[j][2]}" if j > i else ""))
        i = j + 1
    return " · ".join(parts)


def plans():
    allc = chapters(BOOKS)
    bible = []
    for d in range(365):
        chs = allc[round(d * len(allc) / 365): round((d + 1) * len(allc) / 365)]
        bible.append({"r": label(chs), "c": [[n, code, c] for n, code, c in chs]})
    ntc = chapters(BOOKS[39:])
    nt, k, day = [], 0, dt.date.fromisoformat(START)
    while k < len(ntc):
        if day.weekday() < 5:
            n, code, c = ntc[k]
            nt.append({"r": f"{n} {c}", "c": [[n, code, c]]})
            k += 1
        else:
            nt.append({"r": "Catch-up day", "c": []})
        day += dt.timedelta(days=1)
    return {"start": START, "plans": {"bible": bible, "nt": nt},
            "names": {"bible": "Whole Bible in 2027", "nt": "New Testament in 2027"},
            "days": {"bible": len(bible), "nt": len(nt)}}


if __name__ == "__main__":
    p = plans()
    print(p["days"], p["plans"]["bible"][0]["r"], "|", p["plans"]["bible"][-1]["r"], "|", p["plans"]["nt"][0]["r"], p["plans"]["nt"][-1]["r"])
