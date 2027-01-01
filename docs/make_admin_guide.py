"""Admin guide for the VA Central church-site tools (PDF).
Output: docs/admin-guide.pdf          Run: python3 docs/make_admin_guide.py
"""
import pathlib, shutil, subprocess

HERE = pathlib.Path(__file__).parent
OUT = HERE / "admin-guide.pdf"
SITE = "https://osalifu.github.io/vacentral-app"
REPO = "https://github.com/osalifu/vacentral-app"
JOBS = "https://docs.google.com/spreadsheets/d/1UnCcHK7-VYOmPNjiNP7AIYKSyVi1bmZc8m7Rcaedl8M/edit"
JOBFORM = "https://docs.google.com/forms/d/1A45HdMU4blTGTnZFDBncmGl3QLUhLKRKT7bdQdfE6-U/edit"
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
<div class="sub">For the app editors who look after the church app &middot; updated December 29, 2026</div></div>

<p>The church app runs on ChMeetings. Next to it we built our own set of pages that do things ChMeetings cannot:
a full sermon library, a Bible reader in English and Asante Twi, seasonal pages, announcements that expire on their own,
a verse of the day, Daily Bread, a Sunday companion with sermon notes, a weekly Bible quiz, reminders, a page for each ministry,
a weekly WhatsApp picture and visitor counts. We also redesigned the church's ChMeetings form pages. This guide explains what each tool does, how to change its content, and what to do when something goes wrong.</p>

<div class="box tip"><b>In short:</b> almost everything updates by itself every 30 minutes.
Your weekly jobs: keep the <b>Announcements sheet</b> up to date, fill in <b>Sunday's theme and scriptures</b> before each Sunday,
and approve the <b>Saturday batch of push messages</b> (section 3). Everything else is a once-a-season edit.</div>

<h3>Files you edit online</h3>
<table><tr><th>File (click to open)</th><th>What it updates</th><th>What you do</th></tr>
<tr><td><a href="{SHEET}"><b>Announcements sheet</b></a></td><td>The News page</td><td>Add one row per announcement</td></tr>
<tr><td><a href="{JOBS}"><b>VA Central Job Board sheet</b></a></td><td>The Job Opportunities page</td><td>Tick <b>Approved</b> for genuine jobs</td></tr>
<tr><td><a href="{JOBFORM}"><b>Share a Job Opening form</b></a></td><td>The form members use to send in jobs</td><td>Only open it to change the questions</td></tr></table>
<p>Sign in to Google with an account that has edit access. If you can't edit a file, ask the app editor to share it with you as an Editor. Steps are in section 3.</p>

<div class="toc">
<div>1. The tools at a glance</div><div>2. Where they appear in the app</div><div>3. Weekly tasks: announcements, Sunday, push messages</div><div>4. Service times and special events</div><div>5. Seasonal pages and the pastor's message</div><div>6. Sermon library</div><div>7. Sermon notes and the Bible quiz</div><div>8. Bible reader and verse of the day</div><div>9. Daily Bread, Sunday and Reminders</div><div>10. Ministry pages, This Week and Find us</div><div>11. Building Fund page</div><div>12. Weekly WhatsApp picture</div><div>13. Premium ChMeetings pages</div><div>14. Visitor counts</div><div>15. How the automation works</div><div>16. Checking that it works; fixing problems</div><div>17. Costs, limits and accounts</div><div>18. For technical helpers</div><div>19. Quick reference</div></div>

<h2 style="break-before:page">1. The tools at a glance</h2>
<table><tr><th>Tool</th><th>Address</th><th>What it does</th><th>Its content comes from</th></tr>
<tr><td><b>Watch</b></td><td><code>/watch/</code></td><td>Next live service with countdown, latest message, every sermon since 2020, search, preachers, short clips viewer, Continue watching, Saved, English&#8596;Twi switch, sermon notes</td><td>YouTube channel (automatic)</td></tr>
<tr><td><b>Season</b></td><td><code>/season/</code></td><td>Christmas, then 31st Night with countdown, then New Year. Switches by date on its own</td><td><code>data/season.json</code></td></tr>
<tr><td><b>News</b></td><td><code>/news/</code></td><td>Current announcements (pinned first) with share buttons, plus this week's schedule</td><td><a href="{SHEET}">Google Sheet</a></td></tr>
<tr><td><b>Bible</b></td><td><code>/bible/</code></td><td>Bible reader inside the app: King James Version and Asante Twi (Nkwa As&#603;m), switch with one tap, every book and chapter</td><td>Stored on the site (<code>static/bible/</code>)</td></tr>
<tr><td><b>Verse</b></td><td><code>/verse/</code></td><td>Verse of the day (KJV), Twi link, shareable verse picture, prayer, daily streak</td><td><code>data/verses.json</code> (159 verses)</td></tr>
<tr><td><b>Daily Bread</b></td><td><code>/daily/</code></td><td>Five minutes with God each morning: verse, the day's reading from the 2027 plan, a prayer; streak and badges</td><td>Verse list + reading plan (automatic)</td></tr>
<tr><td><b>Sunday</b></td><td><code>/sunday/</code></td><td>Before service: watch live, the day's scriptures in KJV and Twi. After service: sermon notes, questions and a link to the quiz</td><td><code>data/sunday.json</code> + sermon notes</td></tr>
<tr><td><b>Bible quiz</b></td><td><code>/quiz/</code></td><td>Five questions on the latest sermon (3 on the message, 2 on its scriptures), score, streak, earlier quizzes</td><td><code>data/quizzes.json</code> (written by Claude)</td></tr>
<tr><td><b>Reminders</b></td><td><code>/reminders/</code></td><td>Members pick reminders (Sunday, Daily Bread, events) that go into their phone's calendar and update themselves</td><td>Church calendar (automatic)</td></tr>
<tr><td><b>This Week</b></td><td><code>/thisweek/</code></td><td>Every meeting Monday to Sunday, tonight's meeting on top, Call in, Directions, Add to calendar</td><td>Church calendar (automatic)</td></tr>
<tr><td><b>Coming Up</b></td><td><code>/special/</code></td><td>Home card for special events only (Christmas Day, Cross Over, fasting, conventions); next Sunday service when there are none</td><td><code>config.json</code> (<code>special</code>, <code>coming_up</code>, <code>fast</code>, <code>conventions</code>)</td></tr>
<tr><td><b>Ministries</b></td><td><code>/ministry/</code></td><td>One living page per ministry (8): next meeting, weekly feature, leader, videos, Join button</td><td><code>config.json</code> (<code>ministries</code>)</td></tr>
<tr><td><b>Find us</b></td><td><code>/map/</code></td><td>One map with Map, Satellite, Hybrid and Street View buttons, plus Directions</td><td><code>config.json</code> (<code>map</code>)</td></tr>
<tr><td><b>Building Fund</b></td><td><code>/building/</code></td><td>Progress toward the goal, milestones, story and Give button. <b>Not linked in the app yet</b></td><td><code>config.json</code> (<code>building_fund</code>)</td></tr>
<tr><td><b>Staff: notifications</b></td><td><code>/staff/notifications/</code></td><td>Ready-to-send push messages for the week, written from the calendar</td><td>Church calendar (automatic)</td></tr>
<tr><td><b>Weekly</b></td><td><code>/weekly/</code></td><td>A ready-made picture and message for the church WhatsApp groups</td><td>Service times + announcements + latest sermon</td></tr>
<tr><td><b>Today</b></td><td><code>/home/</code></td><td>The live hub, shown on the app's Home page as two cards: <code>?part=top</code> (greeting + next service countdown, which says LIVE NOW during services) and <code>?part=sermon</code> (Latest Message, plays in place). (<code>?part=events</code>, a row of upcoming meetings, was replaced on Home by the Coming Up card.) Opened on its own (<code>/home/</code>) it is the full page with verse, news and reading plan</td><td>Church calendar + everything above (automatic)</td></tr>
<tr><td><b>Events</b></td><td><code>/events/</code></td><td>Every meeting for the next 5 weeks with filters, "happening now", Call in, Directions, Add to calendar, Details/check-in on ChMeetings</td><td>ChMeetings calendar (automatic)</td></tr>
<tr><td><b>Bible plan</b></td><td><code>/plan/</code></td><td>2027 reading plans (Whole Bible, or New Testament on weekdays) with an in-app KJV reader, Twi link, streaks, progress ring and year map</td><td>Built in; progress saved on each phone</td></tr>
<tr><td><b>Feeds</b></td><td><code>/feeds/sermons.xml</code>, <code>news.xml</code>, <code>events.xml</code></td><td>RSS feeds that ChMeetings' "RSS Feed" card can show natively in the app</td><td>Automatic</td></tr>
<tr><td><b>Hub</b></td><td><code>/</code></td><td>One page that links to all the tools</td><td>&mdash;</td></tr></table>
<p>Every address starts with <b>{SITE}</b>.</p>
<img class="shot" src="{PREVIEW}">

<h2>2. Where they appear in the app</h2>
<p>The app's <b>Home page</b>, top to bottom (December 23, 2026):</p>
<table><tr><th>Card</th><th>What it is</th></tr>
<tr><td>Welcome Home banner</td><td>Picture</td></tr>
<tr><td>Greeting + next service countdown</td><td>Text/HTML card: <code>&lt;iframe src="{SITE}/home/?embed=1&amp;part=top&amp;v=&hellip;"&gt;</code></td></tr>
<tr><td>"A word from our pastor"</td><td>Link card (picture) to the pastor's page</td></tr>
<tr><td>"Latest Message &middot; All sermons" + the latest sermon</td><td>Link card, then a Text/HTML card (<code>/home/?embed=1&amp;part=sermon</code>) that plays the newest sermon in place</td></tr>
<tr><td>"Coming Up &middot; All events" + Coming Up card</td><td>Link card, then a Text/HTML card showing <code>/special/</code> (special events, swipeable)</td></tr>
<tr><td>Christmas at VA Central</td><td>Link card to the Christmas page (seasonal)</td></tr>
<tr><td>Watch Live &middot; Give &middot; Prayer request</td><td>Row of three tiles</td></tr>
<tr><td>"Join us live, wherever you are"</td><td>Link card</td></tr>
<tr><td>Groups &middot; Bible &middot; Contact</td><td>Row of three tiles</td></tr>
<tr><td>I'm New &middot; Events &middot; Sermons</td><td>Row of three tiles</td></tr>
<tr><td>Daily Bread &middot; Sunday &middot; Reminders</td><td>Row of three tiles (added December 22)</td></tr>
<tr><td>Weekly Bible Quiz</td><td>Full-width banner, Link card to <code>{SITE}/quiz/</code> (added December 23)</td></tr>
<tr><td>News &middot; This Week, YouTube, Facebook, Pastor's Desk</td><td>Link cards</td></tr></table>
<div class="box tip"><b>Phones keep old copies.</b> If a Home card still looks old after a site change, raise the <code>v=</code> number in its
address by one (for example <code>v=8</code> to <code>v=9</code>) and save. Members may also need to close and reopen the app.</div>
<p>These cards in the hub are <b>display only</b>: in the app, tapping them does nothing (except "Call in" phone links). The Link cards and tiles
do the navigating, because only ChMeetings Link cards can open app pages on the phone.</p>
<p>The tiles and cards open <b>ChMeetings app pages</b> that each hold one full-screen copy of our page, so members never leave the app:</p>
<table><tr><th>App card</th><th>ChMeetings page</th><th>Shows</th></tr>
<tr><td>Watch Live tile</td><td>Watch (258171)</td><td><code>/watch/</code></td></tr>
<tr><td>Sermons tile, "Latest Message" card</td><td>Sermons (258178)</td><td><code>/watch/?tab=archive</code> (opens on the latest sermon)</td></tr>
<tr><td>Bible tile</td><td>Bible &amp; Devotion (258163)</td><td><code>/bible/</code></td></tr>
<tr><td>"Weekly activities" card</td><td>News (258357)</td><td><code>/news/</code></td></tr>
<tr><td>Christmas card</td><td>Christmas (258370)</td><td><code>/season/</code></td></tr>
<tr><td>(reading plan links)</td><td>Bible plan (258359)</td><td><code>/plan/</code></td></tr>
<tr><td>News &middot; This Week tile</td><td>This Week (258631)</td><td><code>/thisweek/</code></td></tr>
<tr><td>Groups page &rarr; each ministry</td><td>Men 258821, Women 258824, Brothers 258827, Sisters 258829, Youth 258831, Children 258833, Music 258835, APOSA 258837</td><td><code>/ministry/&lt;name&gt;/</code></td></tr></table>
<p>Daily Bread, Sunday, Reminders and the Bible Quiz banner open our pages directly by their web address.</p>
<p>The old ChMeetings cards were <b>hidden, not deleted</b>, so you can switch any of them back (turn "Visible" on).</p>
<h3>Adding a tile or banner</h3>
<p>Tile pictures are 600&times;600 and banners 1200&times;420, made in the same navy-and-gold style by the scripts in <code>app-images</code>
(<code>make_engage_tiles.py</code>, <code>make_quiz_banner.py</code>, <code>make_building_banner.py</code>). In the builder, a tile goes into a row
(Container) with the row's <i>Select Card &rarr; Link &rarr; Add</i>; a banner is a Link card dragged from the left list. Fill in the picture,
<b>Image Alt Text</b> and <b>Link</b>, then Save. Keep rows full (three tiles): a single tile on its own line looks unfinished, so use a banner instead.</p>
<div class="box warn">Don't duplicate a row of tiles: the copy shares its tiles with the original, so editing one changes both.</div>
<h3>Changing a card's link in ChMeetings</h3>
<ol><li>ChMeetings &rarr; <b>Member Access &rarr; Builder</b> &rarr; <b>Customize Your App</b>.</li>
<li>Click the card. For a tile inside a row of three, click the row, then the gear next to the tile's Link.</li>
<li>Change <b>Link</b>, click <b>Save</b>, wait a few seconds, then <b>Save</b> the row too.</li>
<li>Check the order of the Home cards afterwards: saving a row can move it to the top. Drag it back if needed.</li></ol>
<div class="box tip"><b>Useful extras:</b> <code>/watch/?tab=english</code>, <code>?tab=twi</code>, <code>?tab=convention</code>, <code>?tab=clip</code>
open the Watch page on that tab. <code>/news/</code> can also go in a push notification.</div>

<h2>3. Weekly tasks: announcements, Sunday, push messages</h2>
<h3>Announcements</h3>
<p><b>Open the sheet:</b> <a href="{SHEET}" style="word-break:break-all">{SHEET}</a></p>
<p>Announcements live in the Google Sheet <b>"VA Central app &ndash; Announcements (edit me)"</b>. One row = one announcement.
Changes show in the app within 30 minutes.</p>
<table><tr><th>Column</th><th>What to type</th><th>Example</th></tr>
<tr><td>A. Title</td><td>Short headline (required; an empty title hides the row)</td><td>31st Night</td></tr>
<tr><td>B. Details</td><td>One or two sentences: what, when, where</td><td>Cross into 2027 with us&hellip;</td></tr>
<tr><td>C. Show from</td><td>First day to show it, as <b>YYYY-MM-DD</b>. Empty = show now</td><td>2026-12-14</td></tr>
<tr><td>D. Show until</td><td>Last day to show it, as <b>YYYY-MM-DD</b>. Empty = keep showing</td><td>2027-01-01</td></tr>
<tr><td>E. Link</td><td>Optional web address for the button</td><td>{SITE}/watch/</td></tr>
<tr><td>F. Button</td><td>Optional button words (default "Learn more")</td><td>Watch live</td></tr>
<tr><td>G. Pinned</td><td><b>yes</b> to keep it at the top</td><td>yes</td></tr>
<tr><td>H. Picture link</td><td>Optional web address of a picture</td><td></td></tr></table>
<div class="box warn"><b>Keep dates as YYYY-MM-DD.</b> If Google Sheets turns them into 12/14/2026, set the column's format to
<i>Format &rarr; Number &rarr; Plain text</i> and type them again. Expired rows disappear by themselves, so you don't need to delete them.</div>
<p>The sheet must stay shared as <b>"Anyone with the link: Viewer"</b>. If it is made private, the site keeps showing the last copy it read.</p>
<h3>Job board</h3>
<p><b>Job Board sheet:</b> <a href="{JOBS}" style="word-break:break-all">{JOBS}</a><br>
<b>Share a Job Opening form:</b> <a href="{JOBFORM}" style="word-break:break-all">{JOBFORM}</a></p>
<ol><li>Members send in jobs with the form. Each one becomes a new row in the sheet, on the <b>Form Responses 1</b> tab.</li>
<li>Read the row. If the job is genuine, tick <b>Approved</b> (column K). It then shows in the app within a few minutes.</li>
<li>Leave suspicious jobs unticked, such as any that ask for a fee. Approved jobs disappear by themselves after their closing date.</li></ol>
<div class="box warn"><b>Don't type in the Live tab.</b> It fills itself, and it is what the app shows. Keep the sheet private: it holds the details of the people who send in jobs.</div>
<h3>Sunday's theme and scriptures (by Saturday)</h3>
<p>The Sunday page shows the day's theme and the scriptures the preacher will read, in KJV and Twi. Edit <code>data/sunday.json</code> on GitHub
(same way as <code>config.json</code>, section 4):</p>
<pre>{{"date": "2027-01-03", "theme": "The sermon theme",
 "scriptures": [{{"ref": "John 3:16"}}, {{"ref": "Romans 8:28"}}]}}</pre>
<p>Leave theme and scriptures empty when they aren't known; the page then shows the service times and Watch live only.
After the service the page switches by itself to the sermon notes once they are written (section 7).</p>
<h3>Saturday: the week's push messages</h3>
<p>Every Saturday at 9 AM the app editor's Mac shows a reminder. Claude drafts that week's push messages (about one a day, on top of the
automatic ones), the app editor approves them, and they are scheduled in ChMeetings: <b>People &rarr; Send All People: Push Notification</b>,
the small calendar icon next to Send switches to <b>Schedule</b>. Check them under <b>Reports &rarr; Notification History</b> (status "Scheduled").
The page <code>{SITE}/staff/notifications/</code> lists ready-made messages from the calendar.</p>
<ul><li><b>Pushes cannot carry links.</b> Write "Open the app and tap Daily Bread" instead.</li>
<li>Times are whole hours only (11:20 becomes 11:00).</li>
<li>ChMeetings already sends about 30 recurring pushes from <b>Settings &rarr; Automated Tasks</b>: the Sunday 9 AM worship verse, the Sunday 10 AM
check-in, the weekday evening meeting reminders and daily birthday greetings. Don't send the same thing twice.</li>
<li>The ChMeetings API cannot send pushes by itself. Their support suggested publishing a blog post with a notification as a way to automate this;
we have asked follow-up questions (December 23).</li></ul>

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
edit, the old site stays up; see section 16.</div>
<h3>The Coming Up card</h3>
<p>The Home page's Coming Up card shows special events only. Three switches in <code>config.json</code> turn on extra cards; each has a
<code>"_how"</code> line explaining what to fill in:</p>
<ul><li><code>coming_up</code>: day cards such as Christmas Day (a verse, a greeting to share and a button to a page).</li>
<li><code>fast</code>: <b>21 Days of Fasting &amp; Prayer</b>. Off until <code>start</code> is filled in; add the times and the pastor's 21 verses (Day 1 first).
The card then shows "Day N of 21" and the day's verse.</li>
<li><code>conventions</code>: the Easter Convention (from 2027-03-26). Off until the <code>sessions</code> are filled in; then it shows Day N of 3,
today's sessions and a LIVE marker.</li></ul>
<p>The same file holds the church's links (<code>links</code>): Give, Check in, Prayer form and the Bible link formats.
<b>Give</b> opens the app's Give page (card or bank, Cash App, Zelle).</p>

<h3>New member features (December 14, 2026)</h3>
<ul><li><b>Home cards</b> (section 2) are Text/HTML cards holding an iframe. Edit them in the card's code view (the &lt;&gt; button).
If a card's bottom is cut off, raise its height. Hidden, not deleted: the Watch Live banner, "This Week at VA Central", Verse of the Day,
the YouTube "Uploads" playlist (on the web it opened a ChMeetings login box), the Welcome Message card and the old Weekly Activities form card.</li>
<li><b>Look and edge-to-edge pages:</b> every page except the Today hub uses the premium theme in <code>templates/theme.css</code> (midnight navy, ivory, champagne gold, serif headings). On the five app pages the page header image is removed, page Margin is 0 and the page and card Background are dark (#0a0f1e). The card HTML wraps the iframe in <code>&lt;div style="margin:-16px -16px -32px -16px;line-height:0"&gt;</code> so it fills the screen with no padding.</li>
<li><b>Staying inside the app:</b> our pages are also shown as ChMeetings app pages, each holding one Text/HTML card with a full-screen
<code>&lt;iframe src="{SITE}/PAGE/?embed=1"&gt;</code>: the pages listed in section 2. Their old cards are hidden, not deleted. The list of app pages is <code>app_pages</code>
in <code>config.json</code>. </li>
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

<h2>7. Sermon notes and the Bible quiz (Claude)</h2>
<p>For new English, convention and special services (30 minutes or longer, from the last 45 days), the site reads the YouTube
captions and asks Claude, Anthropic's AI model, to write notes: a short summary, the scriptures used, key points and discussion questions.
A "Notes" button then appears on that sermon, and the Sunday page shows the notes after service. At most 2 sermons are processed per run.</p>
<div class="box key"><b>Status: on</b> since December 22, 2026. The Claude key is saved as a GitHub secret.</div>
<h3>Captions come from the church Mac</h3>
<p>YouTube refuses caption downloads from GitHub's servers, so a Mac does that part. Every day at <b>9 AM and 3 PM</b> it downloads the captions of
new English sermons, saves them in <code>data/captions/</code> and sends them to GitHub, which then writes the notes. If the Mac is asleep at those
times it catches up when it wakes. YouTube can take a few hours, sometimes a day or two, to make captions for a long live stream; after 3 days without
captions a sermon is skipped. Log: <code>~/Library/Application Support/VACentral/captions.log</code>. Install on another Mac:
<code>bash scripts/mac/install_captions_job.sh</code>.</p>
<h3>Weekly Bible quiz</h3>
<p>Once a sermon has notes, the next run asks Claude for a quiz: five questions with four choices each, three on the message and two on the
scriptures (Claude is given the KJV text of those verses), each with a short explanation. It appears at <code>/quiz/</code> (the Bible Quiz banner
on Home, and a card on the Sunday page after service). Members' scores and streaks stay on their own phone. Earlier quizzes stay available.
To fix a question, edit <code>data/quizzes.json</code>; to remove a quiz, delete its entry. A quiz is not written again once it exists.</p>
<h3>Changing the key</h3>
<ol><li>Create an API key in the Anthropic Console (console.anthropic.com) and set a monthly spending limit there.</li>
<li>Add it to GitHub as a secret named <b>ANTHROPIC_API_KEY</b>: on {REPO} go to <i>Settings &rarr; Secrets and variables &rarr;
Actions &rarr; New repository secret</i>. Or, in a terminal: <code>gh secret set ANTHROPIC_API_KEY -R osalifu/vacentral-app</code>
and paste the key when asked.</li>
<li>Never paste the key into a file, chat or email.</li></ol>
<h3>Good to know</h3>
<ul><li>Twi services are skipped: YouTube has no Twi captions.</li>
<li>Someone should glance at each new quiz too: Claude writes them from the sermon notes and the KJV text, but they are AI-written.</li>
<li>Sermons without captions, or with fewer than 1,500 words, are skipped and listed in <code>data/recaps_skipped.json</code>.</li>
<li>Notes are AI-written. Someone should glance at each new one. To remove a note, delete its entry from
<code>data/recaps.json</code> and add the video ID to <code>data/recaps_skipped.json</code> so it is not written again.</li>
</ul>

<h2>8. Bible reader and verse of the day</h2>
<p><b>Bible reader</b> (<code>/bible/</code>, the Bible tile): every book and chapter in the King James Version (public domain) and the
Asante Twi <i>Nkwa As&#603;m</i> (Biblica Open Asante Twi Contemporary Bible, free under the CC BY-SA 4.0 licence). Both are stored on our
site, so they load inside the phone app. The licence asks us to show the credit line under each Twi chapter; please leave it there.
Links can open a passage directly: <code>/bible/?v=kjv&amp;ref=JHN.3.16</code> or <code>?v=asw</code> for Twi. The reading plan's Twi buttons use this.</p>
<div class="box warn">The older Twi Bible on Bible.com (Bible Society of Ghana) is copyrighted and Bible.com blocks it inside the phone app, so we can't use it.</div>
<h3>Verse of the day</h3>
<p>159 verses in <code>data/verses.json</code>, one per day in a fixed rotation, so everyone sees the same verse on the same day.
Text is King James Version (public domain); "Read in Twi" opens the passage in our Bible reader.
To add verses, add references to <code>scripts/make_verses.py</code> and run it (section 18).</p>

<h2>9. Daily Bread, Sunday and Reminders</h2>
<p>Three tiles on Home, launched for Christmas 2026. Nothing to edit week to week except Sunday's theme (section 3).</p>
<ul><li><b>Daily Bread</b> (<code>/daily/</code>): three short steps each morning (verse of the day, a reading from the 2027 plan, a prayer) with
a streak and badges. The verse opens in Twi with one tap. Progress is kept on each phone.</li>
<li><b>Sunday</b> (<code>/sunday/</code>): before and during service it shows the countdown, Watch live, the theme and the scriptures in KJV and Twi.
After service it shows the latest sermon's notes, questions to talk about at home and a card to the Bible quiz.</li>
<li><b>Reminders</b> (<code>/reminders/</code>): members choose Sunday service, Daily Bread or events and prayer meetings. They are added to the
phone's own calendar as a subscription, so the times follow the church calendar by themselves. To stop them, members remove the VA Central calendar
in their phone's calendar settings. The page also shows how to turn on the app's own notifications.</li></ul>

<h2>10. Ministry pages, This Week and Find us</h2>
<ul><li><b>Ministry pages</b> (<code>/ministry/</code>, opened from the Groups page): Men, Women, Brothers, Sisters, Youth, Children, Music and APOSA.
Each shows the ministry's next meeting from the calendar, a weekly feature (for example the men's weekly challenge), its leader, related videos
and a Join button that opens that ministry's sign-up form. Text, leaders and photos are in <code>config.json</code> under <code>ministries</code>.</li>
<li><b>This Week</b> (<code>/thisweek/</code>): every meeting this week, including ones already held, with tonight's meeting on top. Automatic from the calendar.</li>
<li><b>Find us</b> (<code>/map/</code>, on the Contact page): one map with Map, Satellite, Hybrid and Street View, and a Directions button.
The pin, the Street View spot and its direction are <code>map</code> in <code>config.json</code>.</li></ul>

<h2>11. Building Fund page</h2>
<p><code>/building/</code> shows the goal, the amount raised as an animated progress bar, four milestones (Foundation, Walls, Roof, Home!),
a short story, a verse (Nehemiah 2:18) and a Give button. Each phone celebrates once when a new milestone is passed.</p>
<div class="box warn"><b>Not in the app yet.</b> The page shows "goal will appear here soon" until the treasurer's figures are entered.
A Building Fund banner is ready (<code>app-images/banner-building.png</code>) to add to Home once the numbers are in.</div>
<p>To update it, edit <code>building_fund</code> in <code>config.json</code> (whole dollars, no commas or $ sign; the figures below are only an example):</p>
<pre>"building_fund": {{"title": "Building our church home", "goal": 500000, "raised": 320000,
  "updated": "2027-01-04", "story": "One or two sentences about the building.", "verse": "Nehemiah 2:18"}}</pre>

<h2>12. Weekly WhatsApp picture</h2>
<p><code>/weekly/</code> always has a fresh picture (1080&times;1350) with the week's services, pinned or current announcements and the latest sermon.
From Sunday 2 PM it switches to the coming week.</p>
<ol><li>Open <b>{SITE}/weekly/</b> on your phone.</li>
<li>Tap <b>Share picture</b> and pick the WhatsApp group, or <b>Copy message</b> / <b>Send as text</b>.</li></ol>
<p>The picture's own address is <code>/weekly/this-week.png</code>.</p>

<h2>13. Premium ChMeetings pages</h2>
<p>These ChMeetings <b>forms</b> were redesigned in the same midnight-and-gold style (December 14, 2026). The forms themselves (the questions
people fill in) did not change, only their header picture and description.</p>
<table><tr><th>Page</th><th>Form</th><th>What's on it</th></tr>
<tr><td>Prayer Requests</td><td>125402</td><td>Header, "how we pray" card, prayer line card (tap to call)</td></tr>
<tr><td>Groups</td><td>125428</td><td>Header, ministries grid, "Want to join a ministry?"</td></tr>
<tr><td>Contact</td><td>135496</td><td>Header, service times, visit us (Maps), call (two numbers), email, map</td></tr>
<tr><td>Give</td><td>125442</td><td>Header, Malachi 3:10 card, Give online card (card or bank; tap to open the form below it), Cash App card (tap to open), Zelle card</td></tr>
<tr><td>I'm New</td><td>125406</td><td>Header, service times (Maps link), "what to expect"</td></tr>
<tr><td>Pastor Ampong's page (Welcome Message)</td><td>125418</td><td>"Meet our pastors" header, profile, about, purpose &amp; mission, 15 core values, then the full story text</td></tr></table>
<h3>Online giving (card or bank)</h3>
<p>Home's Give tile opens the app page <b>Give</b> (ChMeetings &rarr; Member Portal &rarr; Builder; page 260215) with three cards. Its <b>Give online</b> card opens the app page <b>Give online</b> (260213), which holds the giving form and has a Back button. The older Give form (125442) still works for links already shared. The form itself is the church's ChMeetings giving page, <code>vaapoc.chmeetings.com/Giving/D19D7B29DFDB7F59</code>, shown inside the app. Payments go through the church's
Stripe account. In ChMeetings:</p>
<ul><li><b>See gifts:</b> Contributions &rarr; <b>Online Giving</b>.</li>
<li><b>Choose the funds people can pick, the fees and the receipt email:</b> Online Giving &rarr; <b>Giving Settings</b>, then <b>Save Settings</b>. Funds on now: Tithes, Offerings, Building Fund.</li>
<li><b>Change the amount buttons:</b> Giving Settings &rarr; Amount Setup &rarr; <b>Default values</b> (now $20, $50, $100, $200, $500), then Save Settings. Members can always choose <b>Custom Amount</b> and type their own.</li>
<li><b>Money to the bank:</b> Giving Settings shows the payout schedule. If it says <b>Manual</b>, gifts stay in Stripe until someone pays them out; choose Automatic in Stripe's payout settings.</li>
<li><b>Stop online giving:</b> Giving Settings &rarr; <b>Deactivate Online Giving</b>. Hide the Give online card on both Give pages too.</li></ul>
<h3>Changing what they say</h3>
<p>Most of the words are <b>inside pictures</b>, so they look the same on every phone. To change them, the pictures are made again from the
scripts in the <code>app-images</code> folder (<code>make_pages_v3.py</code>, <code>make_pastor_v3.py</code>) and uploaded in place of the old ones:
ChMeetings &rarr; <b>Forms</b> &rarr; the form &rarr; <b>Edit</b> &rarr; the description field. The header picture is changed in the same editor.
Ask your technical helper (or Claude) for this.</p>
<ul><li>Phone numbers, the Cash App link, email and map links are real links under the pictures. Check them after any edit.</li>
<li>Keep the description free of blank lines between paragraphs: the public page shows each one as an extra gap.</li>
<li>The figures on the pastor's profile (15+ years, 8+ nations, 2 diplomas) come from his biography. The pastor should confirm them.</li>
<li>The earlier versions of every page are saved, so any page can be switched back.</li></ul>

<h2>14. Visitor counts</h2>
<p>Our own pages count visits with <b>GoatCounter</b>, a free service that uses <b>no cookies</b> and collects no names, emails or
other personal details, so the app needs no cookie pop-up.</p>
<ul><li><b>Dashboard:</b> <b>vacentral.goatcounter.com</b> (sign in with the church's GoatCounter account).</li>
<li><b>You'll see:</b> visitors and page views per day, the most-visited pages, phone/computer/tablet, and the country, state or city people visit from.</li>
<li><b>Button clicks</b> show in the same list, by name: <i>Call church</i>, <i>Directions (Maps)</i>, <i>Give</i>, <i>Self check-in</i>,
<i>SERMON - latest sermon</i>, <i>Play sermon video</i>.</li>
<li><b>One app open = one visit.</b> The Home page loads three hub cards, but only the top card is counted as a visit.</li>
<li><b>Not counted:</b> ChMeetings' own screens and forms. For forms, use the submissions list in ChMeetings (how many prayer requests, first-time visitors and so on).</li>
<li>Your own visits are counted too. In GoatCounter's settings you can tell it to ignore your browser.</li></ul>
<p>Turning it off: delete the <code>"goatcounter"</code> line in <code>config.json</code>. The site rebuilds without it.</p>

<h2>15. How the automation works</h2>
<p>The code lives in the GitHub repository <b>osalifu/vacentral-app</b>. A GitHub Actions workflow named
<b>"Build church site"</b> runs <b>every 30 minutes</b>, after every change to the repository, and on demand. Each run:</p>
<ol><li>writes sermon notes for up to 2 new sermons, from the captions the church Mac sent;</li>
<li>writes the Bible quiz for the newest sermon with notes, if it has none yet;</li>
<li>reads the YouTube feed and adds new videos to the library;</li>
<li>reads the ChMeetings calendar for the next meetings;</li>
<li>reads the Announcements sheet;</li>
<li>builds every page and draws the WhatsApp picture;</li>
<li>saves updated data back to the repository;</li>
<li>publishes the site on GitHub Pages.</li></ol>
<p>If YouTube or the sheet can't be reached, the run uses the last saved copy, so the site never goes blank.</p>
<div class="box tip"><b>Run it now:</b> {REPO}/actions &rarr; "Build church site" &rarr; <b>Run workflow</b>.
Useful right after editing the sheet.</div>

<h2>16. Checking that it works; fixing problems</h2>
<p>Open {REPO}/actions. A green check means the last run worked; a red cross means it failed (the site keeps the last good version).
Click a run, then the "build-and-deploy" job, to read its log.</p>
<table><tr><th>Problem</th><th>What to check</th></tr>
<tr><td>A new sermon is missing</td><td>Wait 30 minutes (YouTube's feed can lag), or run the workflow by hand. Check the title format (section 6).</td></tr>
<tr><td>A sermon is on the wrong tab</td><td>Its YouTube title. Fix the title on YouTube; the library picks up the new title on the next run if the video is among the latest 15 uploads. Older videos need a technical helper to edit <code>data/archive.json</code>.</td></tr>
<tr><td>An announcement doesn't show</td><td>Dates in YYYY-MM-DD, Title filled in, today between Show from and Show until, sheet still shared by link.</td></tr>
<tr><td>Red cross after editing a file</td><td>Usually a missing comma or quote in <code>config.json</code> or <code>season.json</code>. Open the log, find the line number, fix it.</td></tr>
<tr><td>Countdown shows the wrong time</td><td>Times in <code>config.json</code> are Eastern time, 24-hour (19:00 = 7 PM).</td></tr>
<tr><td>Season page goes to Watch</td><td>No phase covers today's date: expected outside Dec 1 &ndash; Jan 10.</td></tr>
<tr><td>No sermon notes</td><td>Was the church Mac on? Check its log (section 7) and whether a file for the sermon is in <code>data/captions/</code>. If the caption file is there, look at the GitHub run log; "no Claude credentials" means the key is missing.</td></tr>
<tr><td>No quiz for the latest sermon</td><td>The quiz comes after the notes. Look for "Weekly Bible quiz" in the run log.</td></tr>
<tr><td>Sunday page shows last week's theme</td><td>Update <code>data/sunday.json</code> (section 3).</td></tr>
<tr><td>A Home card looks old on a phone</td><td>Raise the <code>v=</code> number in the card's iframe address (section 2); close and reopen the app.</td></tr>
<tr><td>No visits in GoatCounter</td><td>Is <code>"goatcounter": "vacentral"</code> still in <code>config.json</code>? Visits can take a few minutes to show. Ad blockers hide some visitors.</td></tr>
<tr><td>Runs stopped</td><td>GitHub pauses scheduled runs in repositories with no activity for 60 days. Re-enable on the Actions page.</td></tr></table>

<h2>17. Costs, limits and accounts</h2>
<table><tr><th>Item</th><th>Cost</th><th>Notes</th></tr>
<tr><td>GitHub (code, automation, hosting)</td><td>Free</td><td>Public repository. Anyone can read the code and data; nothing private is stored there.</td></tr>
<tr><td>YouTube feed, bible-api.com, bible.com links</td><td>Free</td><td>No accounts needed.</td></tr>
<tr><td>Google Sheets and Form</td><td>Free</td><td>Owned by the app editor's Google account.</td></tr>
<tr><td>GoatCounter (visitor counts)</td><td>Free</td><td>Free plan for non-commercial sites. Account owned by the app editor.</td></tr>
<tr><td>Bible texts</td><td>Free</td><td>KJV is public domain; Asante Twi Nkwa As&#603;m is CC BY-SA 4.0 (keep the credit line).</td></tr>
<tr><td>Sermon notes (Claude)</td><td>About $0.30 per sermon</td><td>Roughly $3&ndash;8 a month at 2&ndash;5 sermons a week. Set a spending limit in the Anthropic Console.</td></tr>
<tr><td>Bible quiz (Claude)</td><td>About $0.02 per quiz</td><td>One a week.</td></tr>
<tr><td>Church Mac</td><td>Free</td><td>Needs to be on (or wake) once a day for captions.</td></tr></table>
<ul><li>Pages need an internet connection.</li>
<li>Updates appear within 30 minutes, not instantly. GitHub's schedule can run a few minutes late at busy times.</li>
<li>Saved and Continue watching are per phone and per browser.</li></ul>

<h2>18. For technical helpers</h2>
<table><tr><th>File</th><th>Purpose</th></tr>
<tr><td><code>config.json</code></td><td>Church details, links, weekly meetings, special events, sheet address, app pages, GoatCounter name</td></tr>
<tr><td><code>data/archive.json</code></td><td>Sermon library (updated automatically)</td></tr>
<tr><td><code>data/season.json</code>, <code>data/verses.json</code></td><td>Seasonal pages; verse list</td></tr>
<tr><td><code>data/announcements.json</code></td><td>Last copy of the sheet (fallback)</td></tr>
<tr><td><code>data/recaps.json</code>, <code>recaps_skipped.json</code></td><td>Sermon notes; sermons skipped for notes</td></tr>
<tr><td><code>templates/*.html</code>, <code>base.css</code>, <code>base.js</code></td><td>Page designs and shared code</td></tr>
<tr><td><code>scripts/build_all.py</code></td><td>Builds every page into <code>_site/</code></td></tr>
<tr><td><code>scripts/calendar_sync.py</code></td><td>Reads meeting times from the public ChMeetings calendar into <code>data/events.json</code></td></tr>
<tr><td><code>templates/home.html</code>, <code>hub-theme.css</code></td><td>Today hub and its <code>?part=</code> cards</td></tr>
<tr><td><code>templates/embed.js</code></td><td>Keeps taps inside the app when pages are shown in ChMeetings</td></tr>
<tr><td><code>templates/bible.html</code>, <code>static/bible/</code></td><td>Bible reader; KJV and Asante Twi texts</td></tr>
<tr><td><code>scripts/common.py</code></td><td>YouTube feed, title sorting rules</td></tr>
<tr><td><code>scripts/recaps.py</code></td><td>Sermon notes with Claude (model <code>claude-opus-5-5</code>)</td></tr>
<tr><td><code>scripts/quiz.py</code>, <code>data/quizzes.json</code></td><td>Weekly Bible quiz with Claude</td></tr>
<tr><td><code>scripts/captions.py</code>, <code>fetch_captions.py</code>, <code>scripts/mac/</code></td><td>Caption download on the church Mac; Mac jobs (captions, Saturday reminder)</td></tr>
<tr><td><code>templates/daily.html</code>, <code>sunday.html</code>, <code>reminders.html</code>, <code>quiz.html</code>, <code>building.html</code></td><td>Daily Bread, Sunday, Reminders, quiz, Building Fund</td></tr>
<tr><td><code>templates/special.html</code>, <code>thisweek.html</code>, <code>ministry.html</code>, <code>map.html</code>, <code>pushkit.html</code></td><td>Coming Up card, This Week, ministry pages, Find us, staff notifications</td></tr>
<tr><td><code>data/sunday.json</code></td><td>This Sunday's theme and scriptures</td></tr>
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
Preview with a different date: add <code>?now=2026-12-31T21:00</code> to any page address. <code>?demo=1</code> shows a page with sample data
(marked "Design preview").
Push to <code>main</code> to publish.</p>

<h2>19. Quick reference</h2>
<table><tr><th>What</th><th>Where</th></tr>
<tr><td>Live site</td><td>{SITE}/</td></tr>
<tr><td>Code and automation</td><td>{REPO} (Actions tab for run history)</td></tr>
<tr><td>Announcements sheet</td><td><a href="{SHEET}">VA Central app &ndash; Announcements (edit me)</a> (Google Sheet)</td></tr>
<tr><td>Job Board sheet</td><td><a href="{JOBS}">VA Central Job Board</a> (Google Sheet)</td></tr>
<tr><td>Job form</td><td><a href="{JOBFORM}">Share a Job Opening</a> (Google Form)</td></tr>
<tr><td>Visitor counts</td><td>vacentral.goatcounter.com</td></tr>
<tr><td>Form pages</td><td>ChMeetings &rarr; Forms (Prayer 125402, Groups 125428, Contact 135496, Give 125442, I'm New 125406, Pastor 125418)</td></tr>
<tr><td>App builder</td><td>ChMeetings &rarr; Member Access &rarr; Builder</td></tr>
<tr><td>Push messages</td><td>ChMeetings &rarr; People &rarr; Send All People: Push Notification; history in Reports &rarr; Notification History; recurring ones in Settings &rarr; Automated Tasks</td></tr>
<tr><td>Weekly Bible quiz</td><td>{SITE}/quiz/</td></tr>
<tr><td>Public events / check in</td><td>vaapoc.chmeetings.com/events?chId=D19D7B29DFDB7F59</td></tr>
<tr><td>YouTube channel</td><td>youtube.com/channel/UCXl_mRm6wVpE4eYO4ELxGIg</td></tr></table>
<h3>Still to do</h3>
<ul><li>Each week: Sunday's theme and scriptures in <code>data/sunday.json</code>.</li>
<li>Building Fund goal and amount raised from the treasurer; then add the Building Fund banner to Home.</li>
<li>Pastor to approve the Christmas, 31st Night and New Year messages.</li>
<li>21 Days of Fasting &amp; Prayer: start date, times and the 21 verses. Easter Convention sessions.</li>
<li>Online giving: set Stripe payouts to Automatic and make a small test gift to confirm it reaches the church's bank.</li>
<li>Decide on the prayer wall, testimonies, full Twi, volunteer sign-up and the personal welcome message.</li>
<li>ChMeetings' answer on scheduling pushes through blog posts.</li>
<li>Pastor to confirm the profile figures on his page (15+ years, 8+ nations, 2 diplomas).</li>
<li>Names of the people who should get form alerts (Prayer, Contact, Groups, First Time Visitor).</li>
<li>The WhatsApp group invite link, for the WhatsApp card.</li></ul>

<div class="foot">VA Central Assembly &middot; The Apostolic Church International &middot; Custom app tools admin guide &middot; January 2027</div>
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
