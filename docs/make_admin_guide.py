"""Admin guide for the VA Central church-site tools (PDF).
Output: docs/admin-guide.pdf          Run: python3 docs/make_admin_guide.py
"""
import pathlib, shutil, subprocess

HERE = pathlib.Path(__file__).parent
OUT = HERE / "admin-guide.pdf"
SITE = "https://osalifu.github.io/vacentral-app"
REPO = "https://github.com/osalifu/vacentral-app"
SHEET = "https://docs.google.com/spreadsheets/d/1vNwiFSSacLLReyKpcrcXF4l5YbnBAw83KsNyyRFaxvs/edit"
PREVIEW = (HERE.parent / "preview" / "preview-all-tools.png").resolve().as_uri()

HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>VA Central app tools: admin guide</title><style>
@page{{size:letter;margin:0.75in 0.85in 0.8in}}
body{{font-family:-apple-system,"Helvetica Neue",Arial,sans-serif;color:#0F172A;font-size:10.3pt;line-height:1.45;margin:0}}
.band{{background:linear-gradient(140deg,#1C3F9E,#0B1F4D);color:#fff;border-radius:14px;padding:22px 26px;margin-bottom:16px}}
.ov{{font-size:8.5pt;font-weight:800;letter-spacing:.18em;color:#FFD45C}}
h1{{font-size:24pt;margin:4px 0 2px;letter-spacing:-.01em}}
.sub{{opacity:.82;font-size:10pt}}
h2{{color:#16337F;font-size:14pt;margin:22px 0 6px;padding-bottom:4px;border-bottom:2px solid #E2E8F0}}
h3{{font-size:11pt;margin:14px 0 3px}}
p{{margin:5px 0}}
ul,ol{{margin:4px 0 0;padding-left:22px}} li{{margin:3px 0}} li::marker{{color:#16337F;font-weight:700}}
h2,h3{{break-after:avoid}} li,tr,.box,pre{{break-inside:avoid}}
table{{width:100%;border-collapse:collapse;margin:6px 0;font-size:9.4pt}}
th{{text-align:left;background:#EEF2FF;color:#16337F;padding:6px 8px;font-size:8.6pt;letter-spacing:.04em}}
td{{padding:6px 8px;border-bottom:1px solid #E2E8F0;vertical-align:top}}
code,pre{{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:8.8pt}}
code{{background:#F1F5F9;padding:1px 4px;border-radius:4px}}
pre{{background:#0F172A;color:#E2E8F0;border-radius:8px;padding:10px 12px;white-space:pre-wrap;margin:6px 0}}
.box{{border-radius:10px;padding:10px 14px;margin:8px 0}}
.tip{{background:#ECFDF5;border-left:4px solid #10B981}}
.warn{{background:#FEF3C7;border-left:4px solid #F59E0B}}
.key{{background:#EEF2FF;border-left:4px solid #4F46E5}}
.shot{{display:block;max-height:4.2in;max-width:100%;margin-left:auto!important;margin-right:auto!important;border-radius:10px;border:1px solid #E2E8F0;margin:8px 0}}
.toc{{columns:2;font-size:9.6pt;margin:6px 0 0}} .toc div{{margin:2px 0}}
.pb{{break-before:page}}
.foot{{margin-top:24px;font-size:8.5pt;color:#64748B;border-top:1px solid #E2E8F0;padding-top:8px}}
</style></head><body>

<div class="band"><div class="ov">VA CENTRAL ASSEMBLY &middot; CHURCH APP</div>
<h1>Custom tools: admin guide</h1>
<div class="sub">For the app editors who look after the church app &middot; December 14, 2026</div></div>

<p>The church app runs on ChMeetings. Next to it we built our own set of pages that do things ChMeetings cannot:
a full sermon library, seasonal pages, announcements that expire on their own, a verse of the day and a weekly
WhatsApp picture. This guide explains what each tool does, how to change its content, and what to do when something goes wrong.</p>

<div class="box tip"><b>In short:</b> almost everything updates by itself every 30 minutes.
Your weekly job is to keep the <b>Announcements sheet</b> up to date. Everything else is a once-a-season edit.</div>

<div class="toc">
<div>1. The tools at a glance</div><div>2. Where they appear in the app</div>
<div>3. Weekly task: announcements</div><div>4. Service times and special events</div>
<div>5. Seasonal pages and the pastor's message</div><div>6. Sermon library</div>
<div>7. Sermon notes (Claude)</div><div>8. Verse of the day</div>
<div>9. Weekly WhatsApp picture</div><div>10. How the automation works</div>
<div>11. Checking that it works; fixing problems</div><div>12. Costs, limits and accounts</div>
<div>13. For technical helpers</div><div>14. Quick reference</div>
</div>

<h2>1. The tools at a glance</h2>
<table><tr><th>Tool</th><th>Address</th><th>What it does</th><th>Its content comes from</th></tr>
<tr><td><b>Watch</b></td><td><code>/watch/</code></td><td>Next live service with countdown, latest message, every sermon since 2020, search, preachers, short clips viewer, Continue watching, Saved, English&#8596;Twi switch, sermon notes</td><td>YouTube channel (automatic)</td></tr>
<tr><td><b>Season</b></td><td><code>/season/</code></td><td>Christmas, then 31st Night with countdown, then New Year. Switches by date on its own</td><td><code>data/season.json</code></td></tr>
<tr><td><b>News</b></td><td><code>/news/</code></td><td>Current announcements (pinned first) with share buttons, plus this week's schedule</td><td>Google Sheet</td></tr>
<tr><td><b>Verse</b></td><td><code>/verse/</code></td><td>Verse of the day (KJV), Twi link, shareable verse picture, prayer, daily streak</td><td><code>data/verses.json</code> (159 verses)</td></tr>
<tr><td><b>Weekly</b></td><td><code>/weekly/</code></td><td>A ready-made picture and message for the church WhatsApp groups</td><td>Service times + announcements + latest sermon</td></tr>
<tr><td><b>Today</b></td><td><code>/home/</code></td><td>The live hub: greeting, next service countdown (turns red and says LIVE NOW during services), "Call in" when a phone meeting is on, coming up, latest message, verse, rotating news, reading plan progress, 8 quick actions. <code>?embed=1</code> is the version made for an app card</td><td>Church calendar + everything above (automatic)</td></tr>
<tr><td><b>Events</b></td><td><code>/events/</code></td><td>Every meeting for the next 5 weeks with filters, "happening now", Call in, Directions, Add to calendar, Details/check-in on ChMeetings</td><td>ChMeetings calendar (automatic)</td></tr>
<tr><td><b>Bible plan</b></td><td><code>/plan/</code></td><td>2027 reading plans (Whole Bible, or New Testament on weekdays) with an in-app KJV reader, Twi link, streaks, progress ring and year map</td><td>Built in; progress saved on each phone</td></tr>
<tr><td><b>Feeds</b></td><td><code>/feeds/sermons.xml</code>, <code>news.xml</code>, <code>events.xml</code></td><td>RSS feeds that ChMeetings' "RSS Feed" card can show natively in the app</td><td>Automatic</td></tr>
<tr><td><b>Hub</b></td><td><code>/</code></td><td>One page that links to all the tools</td><td>&mdash;</td></tr></table>
<p>Every address starts with <b>{SITE}</b>.</p>
<img class="shot" src="{PREVIEW}">

<h2>2. Where they appear in the app</h2>
<p>These Home page cards in ChMeetings now open our pages (changed December 14, 2026):</p>
<table><tr><th>App card</th><th>Opens</th></tr>
<tr><td>Watch Live banner ("Watch live on YouTube" button)</td><td><code>/watch/</code></td></tr>
<tr><td>Watch Live tile</td><td><code>/watch/</code></td></tr>
<tr><td>Sermons tile</td><td><code>/watch/?tab=archive</code> (opens the full sermon list)</td></tr>
<tr><td>Bible tile</td><td><code>/verse/</code></td></tr>
<tr><td>Christmas card "Celebrate Christ's Birth"</td><td><code>/season/</code></td></tr>
<tr><td>"Weekly activities" card (near the bottom of Home)</td><td><code>/news/</code> (a Link card with the same picture; the old Weekly Activities form card is hidden)</td></tr></table>
<p>The old ChMeetings pages were kept (not deleted), so you can switch any card back.</p>
<h3>Changing a card's link in ChMeetings</h3>
<ol><li>ChMeetings &rarr; <b>Member Access &rarr; Builder</b> &rarr; <b>Customize Your App</b>.</li>
<li>Click the card. For a tile inside a row of three, click the row, then the gear next to the tile's Link.</li>
<li>Change <b>Link</b>, click <b>Save</b>, wait a few seconds, then <b>Save</b> the row too.</li>
<li>Check the order of the Home cards afterwards: saving a row can move it to the top. Drag it back if needed.</li></ol>
<div class="box tip"><b>Useful extras:</b> <code>/watch/?tab=english</code>, <code>?tab=twi</code>, <code>?tab=convention</code>, <code>?tab=clip</code>
open the Watch page on that tab. <code>/news/</code> can also go in a push notification.</div>

<h2>3. Weekly task: announcements</h2>
<p>Announcements live in the Google Sheet <b>"VA Central app &ndash; Announcements (edit me)"</b>. One row = one announcement.
Changes show in the app within 30 minutes.</p>
<table><tr><th>Column</th><th>What to type</th><th>Example</th></tr>
<tr><td>A. Title</td><td>Short headline (required; an empty title hides the row)</td><td>31st Night</td></tr>
<tr><td>B. Details</td><td>One or two sentences: what, when, where</td><td>Cross into 2027 with us&hellip;</td></tr>
<tr><td>C. Show from</td><td>First day to show it, as <b>YYYY-MM-DD</b>. Empty = show now</td><td>2026-12-14</td></tr>
<tr><td>D. Show until</td><td>Last day to show it, as <b>YYYY-MM-DD</b>. Empty = keep showing</td><td>2027-01-01</td></tr>
<tr><td>E. Link</td><td>Optional web address for the button</td><td>{SITE}/watch/</td></tr>
<tr><td>F. Button</td><td>Optional button words (default "Learn more")</td><td>Watch live</td></tr>
<tr><td>G. Pinned</td><td><b>yes</b> to keep it at the top</td><td>yes</td></tr></table>
<div class="box warn"><b>Keep dates as YYYY-MM-DD.</b> If Google Sheets turns them into 12/14/2026, set the column's format to
<i>Format &rarr; Number &rarr; Plain text</i> and type them again. Expired rows disappear by themselves, so you don't need to delete them.</div>
<p>The sheet must stay shared as <b>"Anyone with the link: Viewer"</b>. If it is made private, the site keeps showing the last copy it read.</p>

<h2>4. Service times, the calendar and special events</h2>
<div class="box key"><b>Changed December 14, 2026: meeting times now come from the ChMeetings calendar.</b> Add, move or cancel a meeting in
ChMeetings (Events / Calendar) and, within 30 minutes, the Watch countdown, Today, Events, News "This week" and the WhatsApp picture all follow.
Nothing to edit here for regular meetings.</div>
<p><code>config.json</code> is still used for: friendlier names and subtitles (for example "First Service &middot; International (English)" for the
calendar's "Sunday International Service"), which services are streamed (<code>"stream": true</code>), one-off events that are <b>not</b>
on the ChMeetings calendar (<code>"special"</code>, such as 31st Night), and the backup schedule if the calendar can't be reached.</p>
<h3>Editing on the GitHub website (no software needed)</h3>
<ol><li>Open <b>{REPO}</b> and sign in.</li>
<li>Click <code>config.json</code>, then the pencil icon (<i>Edit this file</i>).</li>
<li>Make the change, then click <b>Commit changes</b>. The site rebuilds in about 2 minutes.</li></ol>
<p>A weekly meeting (day: 0 = Sunday, 1 = Monday &hellip; 6 = Saturday; times in 24-hour Eastern time):</p>
<pre>{{"day": 3, "start": "20:00", "end": "21:30", "name": "Twi Bible Study",
 "sub": "Asante Twi", "where": "Teleconference"}}</pre>
<p>Add <code>"stream": true</code> only for services that are live on YouTube; those get the Watch page countdown.
A one-off event goes in <code>"special"</code>, with full date and time:</p>
<pre>{{"start": "2026-12-31T20:00", "end": "2027-01-01T02:00", "name": "31st Night",
 "sub": "Crossing into 2027 together", "where": "In person &amp; live", "stream": true}}</pre>
<div class="box warn"><b>Commas and quotes matter.</b> Every item except the last in a list ends with a comma. If the build fails after an
edit, the old site stays up; see section 11.</div>
<p>The same file holds the church's links (<code>links</code>): Give, Check in, Prayer form and the Bible link formats.
<b>Give</b> still points to the app's main page until the correct online-giving page is chosen.</p>

<h3>New member features (December 14, 2026)</h3>
<ul><li><b>Today hub</b> is on the app's Home page, right under the Welcome Home banner, in a <b>Text/HTML</b> card containing
<code>&lt;iframe src="{SITE}/home/?embed=1" style="width:100%;height:1460px;border:0;display:block"&gt;&lt;/iframe&gt;</code>
(edit it in the card's code view, the &lt;&gt; button). If the bottom is cut off, raise the height.</li>
<li><b>Home page order now:</b> Welcome Home, Today hub, the tiles, Christmas card, pastor card, Weekly activities. These old cards
are <b>hidden, not deleted</b> (turn "Visible" back on to restore): the Watch Live banner, "This Week at VA Central", Verse of the Day,
the YouTube "Uploads" playlist (on the web it opened a ChMeetings login box) and the old Weekly Activities form card.</li>
<li><b>Look and edge-to-edge pages:</b> every page except the Today hub uses the premium theme in <code>templates/theme.css</code> (midnight navy, ivory, champagne gold, serif headings). On the five app pages the page header image is removed, page Margin is 0 and the page and card Background are dark (#0a0f1e). The card HTML wraps the iframe in <code>&lt;div style="margin:-16px -16px -32px -16px;line-height:0"&gt;</code> so it fills the screen with no padding.</li>
<li><b>Staying inside the app:</b> our pages are also shown as ChMeetings app pages, each holding one Text/HTML card with a full-screen
<code>&lt;iframe src="{SITE}/PAGE/?embed=1"&gt;</code>: Watch (page 258171, <code>/watch/</code>), Sermons (258178, <code>/watch/?tab=archive</code>),
Bible &amp; Devotion (258163, <code>/verse/</code>), News (258357, <code>/news/</code>) and Bible plan (258359, <code>/plan/</code>). The Watch Live, Sermons and
Bible tiles and the Weekly activities card open these pages. Their old cards are hidden, not deleted. The list of app pages is <code>app_pages</code>
in <code>config.json</code>. In the <b>phone app</b> the Today hub has no buttons (the phone app would open them outside the app); the tiles do the navigating.</li>
<li><b>Sermon journal:</b> on the Watch page, "Take notes" opens a notebook for that sermon with reflection questions. Notes stay on the
member's phone, can be shared, and are listed under "&#9825; Saved".</li>
<li><b>Install on phone:</b> the site can be added to a phone's home screen (Share &rarr; Add to Home Screen); it opens on Today and works offline
for pages already visited.</li>
<li><b>RSS cards:</b> in the builder, add an "RSS Feed" card with <code>{SITE}/feeds/sermons.xml</code> (or news / events) to show them natively.</li></ul>
<h2>5. Seasonal pages and the pastor's message</h2>
<p><code>/season/</code> shows one "phase" at a time, chosen by date. All text is in <code>data/season.json</code>:</p>
<table><tr><th>Phase</th><th>Shows</th><th>Content</th></tr>
<tr><td>christmas</td><td>Dec 1 &ndash; Dec 25</td><td>Matthew 1:23, Christmas service times, three Christmas gifts that cost nothing</td></tr>
<tr><td>crossover</td><td>Dec 26 &ndash; Jan 1, 2 AM</td><td>Joshua 3:5, 31st Night countdown and calendar button</td></tr>
<tr><td>newyear</td><td>Jan 1, 2 AM &ndash; Jan 10</td><td>Isaiah 43:19, New Year encouragement</td></tr></table>
<p>Outside these dates the page sends visitors to the Watch page, so the Christmas card can stay in the app safely.</p>
<h3>The pastor's message: approval switch</h3>
<p>Each phase has a <b>message</b> block that stays hidden until the pastor approves the text. To publish it,
paste the approved paragraphs and change <code>false</code> to <code>true</code>:</p>
<pre>{{"type": "message", "approved": true,
 "title": "A Christmas message for you",
 "from_line": "Pastor Samuel &amp; Lady Joyce Ampong",
 "paragraphs": ["First paragraph&hellip;", "Second paragraph&hellip;"]}}</pre>
<div class="box key"><b>Rule:</b> never set <code>"approved": true</code> before the pastor has signed off on the exact words.</div>
<p>For next year: change the years in each phase's <code>from</code>/<code>until</code> and the 31st Night date in <code>config.json</code>.</p>

<h2>6. Sermon library</h2>
<p>Nothing to do: new YouTube uploads appear within 30 minutes. The library holds about 980 videos back to 2020,
sorted into English, Twi, Conventions &amp; specials and Clips using the video titles.</p>
<ul><li><b>Titles drive the sorting.</b> The best format is <code>MESSAGE TITLE // PASTOR NAME // FIRST SERVICE</code>
(or <code>TWI SERVICE</code>, or the convention name). Videos of 3 minutes or less, and short videos with casual titles (for example with #hashtags), count as clips.</li>
<li>Failed or test streams (under 2 minutes, titled "Live stream" or "test") are left out.</li>
<li>Older videos without an exact date show the year only.</li>
<li>Watch history, Continue watching and Saved are kept on each person's own phone; nobody signs in.</li></ul>
<p>Share links: <code>/watch/?v=VIDEO_ID</code> opens one sermon; <code>/watch/?notes=VIDEO_ID</code> opens its notes.</p>

<h2>7. Sermon notes (Claude)</h2>
<p>For new English, convention and special services (30 minutes or longer, from the last 45 days), the site reads the YouTube
captions and asks Claude, Anthropic's AI model, to write notes: a short summary, the scriptures used, key points and discussion questions.
A "Notes" button then appears on that sermon. At most 2 sermons are processed per run.</p>
<div class="box warn"><b>Status: switched off until a Claude API key is added.</b> Until then the site simply skips this step.</div>
<h3>Turning it on (once)</h3>
<ol><li>Create an API key in the Anthropic Console (console.anthropic.com) and set a monthly spending limit there.</li>
<li>Add it to GitHub as a secret named <b>ANTHROPIC_API_KEY</b>: on {REPO} go to <i>Settings &rarr; Secrets and variables &rarr;
Actions &rarr; New repository secret</i>. Or, in a terminal: <code>gh secret set ANTHROPIC_API_KEY -R osalifu/vacentral-app</code>
and paste the key when asked.</li>
<li>Never paste the key into a file, chat or email.</li></ol>
<h3>Good to know</h3>
<ul><li>Twi services are skipped: YouTube has no Twi captions.</li>
<li>Sermons without captions, or with fewer than 1,500 words, are skipped and listed in <code>data/recaps_skipped.json</code>.</li>
<li>Notes are AI-written. Someone should glance at each new one. To remove a note, delete its entry from
<code>data/recaps.json</code> and add the video ID to <code>data/recaps_skipped.json</code> so it is not written again.</li>
<li>YouTube sometimes blocks caption downloads from GitHub's servers. If notes never appear, the run log (section 11) will say so.</li></ul>

<h2>8. Verse of the day</h2>
<p>159 verses in <code>data/verses.json</code>, one per day in a fixed rotation, so everyone sees the same verse on the same day.
Text is King James Version (public domain); "Read in Twi" opens the Asante Twi Bible on bible.com.
To add verses, add references to <code>scripts/make_verses.py</code> and run it (section 13).</p>

<h2>9. Weekly WhatsApp picture</h2>
<p><code>/weekly/</code> always has a fresh picture (1080&times;1350) with the week's services, pinned or current announcements and the latest sermon.
From Sunday 2 PM it switches to the coming week.</p>
<ol><li>Open <b>{SITE}/weekly/</b> on your phone.</li>
<li>Tap <b>Share picture</b> and pick the WhatsApp group, or <b>Copy message</b> / <b>Send as text</b>.</li></ol>
<p>The picture's own address is <code>/weekly/this-week.png</code>.</p>

<h2>10. How the automation works</h2>
<p>The code lives in the GitHub repository <b>osalifu/vacentral-app</b>. A GitHub Actions workflow named
<b>"Build church site"</b> runs <b>every 30 minutes</b>, after every change to the repository, and on demand. Each run:</p>
<ol><li>writes sermon notes for up to 2 new sermons (only with a Claude key);</li>
<li>reads the YouTube feed and adds new videos to the library;</li>
<li>reads the Announcements sheet;</li>
<li>builds every page and draws the WhatsApp picture;</li>
<li>saves updated data back to the repository;</li>
<li>publishes the site on GitHub Pages.</li></ol>
<p>If YouTube or the sheet can't be reached, the run uses the last saved copy, so the site never goes blank.</p>
<div class="box tip"><b>Run it now:</b> {REPO}/actions &rarr; "Build church site" &rarr; <b>Run workflow</b>.
Useful right after editing the sheet.</div>

<h2>11. Checking that it works; fixing problems</h2>
<p>Open {REPO}/actions. A green check means the last run worked; a red cross means it failed (the site keeps the last good version).
Click a run, then the "build-and-deploy" job, to read its log.</p>
<table><tr><th>Problem</th><th>What to check</th></tr>
<tr><td>A new sermon is missing</td><td>Wait 30 minutes (YouTube's feed can lag), or run the workflow by hand. Check the title format (section 6).</td></tr>
<tr><td>A sermon is on the wrong tab</td><td>Its YouTube title. Fix the title on YouTube; the library picks up the new title on the next run if the video is among the latest 15 uploads. Older videos need a technical helper to edit <code>data/archive.json</code>.</td></tr>
<tr><td>An announcement doesn't show</td><td>Dates in YYYY-MM-DD, Title filled in, today between Show from and Show until, sheet still shared by link.</td></tr>
<tr><td>Red cross after editing a file</td><td>Usually a missing comma or quote in <code>config.json</code> or <code>season.json</code>. Open the log, find the line number, fix it.</td></tr>
<tr><td>Countdown shows the wrong time</td><td>Times in <code>config.json</code> are Eastern time, 24-hour (19:00 = 7 PM).</td></tr>
<tr><td>Season page goes to Watch</td><td>No phase covers today's date: expected outside Dec 1 &ndash; Jan 10.</td></tr>
<tr><td>No sermon notes</td><td>Is the secret set? The log line "no Claude credentials" means no key. Captions may be missing or blocked.</td></tr>
<tr><td>Runs stopped</td><td>GitHub pauses scheduled runs in repositories with no activity for 60 days. Re-enable on the Actions page.</td></tr></table>

<h2>12. Costs, limits and accounts</h2>
<table><tr><th>Item</th><th>Cost</th><th>Notes</th></tr>
<tr><td>GitHub (code, automation, hosting)</td><td>Free</td><td>Public repository. Anyone can read the code and data; nothing private is stored there.</td></tr>
<tr><td>YouTube feed, bible-api.com, bible.com links</td><td>Free</td><td>No accounts needed.</td></tr>
<tr><td>Google Sheet</td><td>Free</td><td>Owned by the app editor's Google account.</td></tr>
<tr><td>Sermon notes (Claude)</td><td>About $0.30 per sermon</td><td>Roughly $3&ndash;8 a month at 2&ndash;5 sermons a week. Set a spending limit in the Anthropic Console.</td></tr></table>
<ul><li>Pages need an internet connection.</li>
<li>Updates appear within 30 minutes, not instantly. GitHub's schedule can run a few minutes late at busy times.</li>
<li>Saved and Continue watching are per phone and per browser.</li></ul>

<h2>13. For technical helpers</h2>
<table><tr><th>File</th><th>Purpose</th></tr>
<tr><td><code>config.json</code></td><td>Church details, links, weekly meetings, special events, sheet address</td></tr>
<tr><td><code>data/archive.json</code></td><td>Sermon library (updated automatically)</td></tr>
<tr><td><code>data/season.json</code>, <code>data/verses.json</code></td><td>Seasonal pages; verse list</td></tr>
<tr><td><code>data/announcements.json</code></td><td>Last copy of the sheet (fallback)</td></tr>
<tr><td><code>data/recaps.json</code>, <code>recaps_skipped.json</code></td><td>Sermon notes; sermons skipped for notes</td></tr>
<tr><td><code>templates/*.html</code>, <code>base.css</code>, <code>base.js</code></td><td>Page designs and shared code</td></tr>
<tr><td><code>scripts/build_all.py</code></td><td>Builds every page into <code>_site/</code></td></tr>
<tr><td><code>scripts/common.py</code></td><td>YouTube feed, title sorting rules</td></tr>
<tr><td><code>scripts/recaps.py</code></td><td>Sermon notes with Claude (model <code>claude-opus-5-5</code>)</td></tr>
<tr><td><code>scripts/seed_archive.py</code>, <code>make_verses.py</code></td><td>One-off setup: full library import; verse list</td></tr>
<tr><td><code>.github/workflows/site.yml</code></td><td>The 30-minute automation</td></tr></table>
<h3>Working on a computer</h3>
<pre>git clone {REPO}.git &amp;&amp; cd vacentral-app
python3 scripts/build_all.py --offline     # build from saved data, no internet
python3 scripts/build_all.py               # build with fresh YouTube + sheet data
open _site/index.html                      # look at the result (Mac)
python3 scripts/recaps.py --id VIDEO_ID    # notes for one sermon (needs a Claude key)
python3 scripts/recaps.py --max 3 --days 90
python3 scripts/make_verses.py             # fetch text for newly added verses</pre>
<p>Needs Python 3.12, <code>pip install anthropic yt-dlp</code>, and Google Chrome for the WhatsApp picture.
Preview with a different date: add <code>?now=2026-12-31T21:00</code> to any page address.
Push to <code>main</code> to publish.</p>

<h2>14. Quick reference</h2>
<table><tr><th>What</th><th>Where</th></tr>
<tr><td>Live site</td><td>{SITE}/</td></tr>
<tr><td>Code and automation</td><td>{REPO} (Actions tab for run history)</td></tr>
<tr><td>Announcements sheet</td><td>Google Drive: "VA Central app &ndash; Announcements (edit me)"</td></tr>
<tr><td>App builder</td><td>ChMeetings &rarr; Member Access &rarr; Builder</td></tr>
<tr><td>Public events / check in</td><td>vaapoc.chmeetings.com/events?chId=D19D7B29DFDB7F59</td></tr>
<tr><td>YouTube channel</td><td>youtube.com/channel/UCXl_mRm6wVpE4eYO4ELxGIg</td></tr></table>
<h3>Still to do</h3>
<ul><li>Pastor to approve the Christmas, 31st Night and New Year messages.</li>
<li>Add the ANTHROPIC_API_KEY secret to turn on sermon notes.</li>
<li>Choose the online-giving page for the Give button.</li>
<li>Friday Prayer time, to add it to the schedule.</li>
<li>2027 dates for conventions and special programs.</li></ul>

<div class="foot">VA Central Assembly &middot; The Apostolic Church International &middot; Custom app tools admin guide &middot; December 2026</div>
</body></html>"""


def main():
    html = HERE / "admin-guide.html"
    html.write_text(HTML)
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not pathlib.Path(chrome).exists():
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT}", html.as_uri()], check=False, capture_output=True)  # Chrome sometimes exits 2 after a good print
    html.unlink()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
