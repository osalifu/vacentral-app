const $ = id => document.getElementById(id);
const Q = new URLSearchParams(location.search);
const CFG = /*__CONFIG__*/null;
const TZ = CFG.timezone;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
// "wall" time = Eastern clock time stored as UTC millis. ?now=2026-12-31T21:00 previews another moment.
const T0 = Date.now();
function wallNow(){
  if (Q.get("now")) return Date.parse(Q.get("now") + ":00Z") + (Date.now() - T0);
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US",{timeZone:TZ,hourCycle:"h23",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit"}).formatToParts(new Date()).map(x=>[x.type,x.value]));
  return Date.UTC(+p.year, p.month-1, +p.day, +p.hour, +p.minute, +p.second);
}
const W = s => Date.parse((s.length === 10 ? s + "T00:00" : s) + ":00Z");
const todayISO = () => new Date(wallNow()).toISOString().slice(0,10);
function toast(msg){ const t=$("toast"); if (!t) return; t.textContent=msg; t.classList.add("show"); clearTimeout(t._h); t._h=setTimeout(()=>t.classList.remove("show"),2200); }
async function shareIt(data){
  try { if (navigator.share) return await navigator.share(data); await navigator.clipboard.writeText([data.text, data.url].filter(Boolean).join(" ")); toast("Copied — paste it anywhere"); } catch(e){}
}
function ics(start, end, title, where, url){
  const f = s => W(s) && new Date(W(s)).toISOString().replace(/[-:]/g,"").slice(0,15);
  const body = ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//VA Central Assembly//Site//EN","BEGIN:VEVENT",
    `UID:${f(start)}-${title.replace(/\W/g,"")}@vacentral`,`DTSTAMP:${new Date().toISOString().replace(/[-:]/g,"").slice(0,15)}Z`,
    `DTSTART;TZID=${TZ}:${f(start)}`,`DTEND;TZID=${TZ}:${f(end)}`,`SUMMARY:${title}`,
    `LOCATION:${(where||CFG.address).replace(/,/g,"\\,")}`, url ? `DESCRIPTION:${url}` : "DESCRIPTION:VA Central Assembly",
    "BEGIN:VALARM","TRIGGER:-PT30M","ACTION:DISPLAY","DESCRIPTION:Starts in 30 minutes","END:VALARM","END:VEVENT","END:VCALENDAR"].join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([body], {type:"text/calendar"})); a.download = title.replace(/[^\w ]+/g,"").trim().replace(/ +/g,"-").toLowerCase() + ".ics"; a.click();
  toast("Calendar invite ready");
}
const link = k => CFG.links[k] || "#";

/*__EMBED_JS__*/
