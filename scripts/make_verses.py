"""One-off: fetch KJV text (public domain) for the daily-verse list into data/verses.json.
Add references to REFS and run again; existing verses are kept."""
import json, time, urllib.parse, urllib.request, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import load_json, save_json

BOOKS = {"Genesis":"GEN","Exodus":"EXO","Numbers":"NUM","Deuteronomy":"DEU","Joshua":"JOS","1 Samuel":"1SA","2 Chronicles":"2CH","Nehemiah":"NEH","Job":"JOB",
 "Psalms":"PSA","Proverbs":"PRO","Ecclesiastes":"ECC","Isaiah":"ISA","Jeremiah":"JER","Lamentations":"LAM","Ezekiel":"EZK","Daniel":"DAN","Joel":"JOL","Micah":"MIC",
 "Habakkuk":"HAB","Zephaniah":"ZEP","Zechariah":"ZEC","Malachi":"MAL","Matthew":"MAT","Mark":"MRK","Luke":"LUK","John":"JHN","Acts":"ACT","Romans":"ROM",
 "1 Corinthians":"1CO","2 Corinthians":"2CO","Galatians":"GAL","Ephesians":"EPH","Philippians":"PHP","Colossians":"COL","1 Thessalonians":"1TH","2 Thessalonians":"2TH",
 "1 Timothy":"1TI","2 Timothy":"2TI","Hebrews":"HEB","James":"JAS","1 Peter":"1PE","2 Peter":"2PE","1 John":"1JN","Revelation":"REV"}
REFS = """Genesis 28:15|Exodus 14:14|Numbers 6:24-26|Deuteronomy 31:6|Deuteronomy 31:8|Joshua 1:9|1 Samuel 12:24|2 Chronicles 7:14|Nehemiah 8:10|Job 19:25
Psalms 1:1-2|Psalms 4:8|Psalms 16:11|Psalms 18:2|Psalms 19:14|Psalms 23:1|Psalms 27:1|Psalms 27:14|Psalms 30:5|Psalms 31:24|Psalms 32:8|Psalms 34:8|Psalms 34:18
Psalms 37:4|Psalms 37:5|Psalms 46:1|Psalms 46:10|Psalms 51:10|Psalms 55:22|Psalms 56:3|Psalms 62:1|Psalms 73:26|Psalms 84:11|Psalms 91:1|Psalms 91:11|Psalms 100:4
Psalms 103:2|Psalms 118:24|Psalms 119:105|Psalms 121:1-2|Psalms 121:8|Psalms 127:1|Psalms 138:8|Psalms 139:14|Psalms 143:8|Psalms 147:3|Proverbs 3:5-6|Proverbs 3:9
Proverbs 4:23|Proverbs 16:3|Proverbs 18:10|Proverbs 22:6|Ecclesiastes 3:1|Isaiah 9:6|Isaiah 26:3|Isaiah 40:29|Isaiah 40:31|Isaiah 41:10|Isaiah 43:2|Isaiah 43:19
Isaiah 54:17|Isaiah 55:8|Isaiah 60:1|Jeremiah 17:7|Jeremiah 29:11|Jeremiah 33:3|Lamentations 3:22-23|Ezekiel 36:26|Daniel 2:22|Joel 2:25|Micah 6:8|Habakkuk 3:19
Zephaniah 3:17|Zechariah 4:6|Malachi 3:10|Matthew 5:14|Matthew 5:16|Matthew 6:33|Matthew 6:34|Matthew 7:7|Matthew 11:28|Matthew 19:26|Matthew 28:20|Mark 9:23
Mark 11:24|Luke 1:37|Luke 6:38|John 1:5|John 3:16|John 8:12|John 8:36|John 10:10|John 11:25|John 14:1|John 14:6|John 14:27|John 15:5|John 16:33|Acts 1:8|Acts 16:31
Romans 5:8|Romans 8:1|Romans 8:18|Romans 8:28|Romans 8:31|Romans 8:37|Romans 10:9|Romans 12:2|Romans 12:12|Romans 15:13|1 Corinthians 2:9|1 Corinthians 10:13
1 Corinthians 13:4|1 Corinthians 15:57|1 Corinthians 16:14|2 Corinthians 4:16|2 Corinthians 5:7|2 Corinthians 5:17|2 Corinthians 9:8|2 Corinthians 12:9|Galatians 2:20
Galatians 5:22-23|Galatians 6:9|Ephesians 2:8|Ephesians 2:10|Ephesians 3:20|Ephesians 4:32|Ephesians 6:10|Philippians 1:6|Philippians 4:4|Philippians 4:6|Philippians 4:7
Philippians 4:13|Philippians 4:19|Colossians 3:2|Colossians 3:23|1 Thessalonians 5:16-18|2 Thessalonians 3:3|1 Timothy 4:12|2 Timothy 1:7|Hebrews 4:16|Hebrews 10:23
Hebrews 11:1|Hebrews 11:6|Hebrews 12:1|Hebrews 13:5|Hebrews 13:8|James 1:5|James 1:17|James 4:8|1 Peter 2:9|1 Peter 5:7|2 Peter 3:9|1 John 1:9|1 John 4:4|1 John 4:18
1 John 5:4|Revelation 3:20|Revelation 21:4"""

def usfm(ref):
    book, cv = ref.rsplit(" ", 1)
    ch, vs = cv.split(":")
    return f"{BOOKS[book]}.{ch}.{vs}"

have = {v["usfm"]: v for v in load_json("verses.json", [])}
for ref in [r.strip() for r in REFS.replace("\n", "|").split("|") if r.strip()]:
    if usfm(ref) in have:
        continue
    url = "https://bible-api.com/" + urllib.parse.quote(ref) + "?translation=kjv"
    for attempt in range(3):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "church-site"}), timeout=20).read())
            text = " ".join(" ".join(v["text"].split()) for v in d["verses"])
            have[usfm(ref)] = {"ref": ref.replace("Psalms", "Psalm"), "usfm": usfm(ref), "text": text}
            print("ok", ref)
            break
        except Exception as ex:
            print("retry", ref, ex); time.sleep(3 * (attempt + 1))
    time.sleep(1.2)
order = [r.strip() for r in REFS.replace("\n", "|").split("|") if r.strip()]
save_json("verses.json", [have[usfm(r)] for r in order if usfm(r) in have])
print(len(have), "verses")
