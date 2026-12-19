/* ---------- inside the ChMeetings app (pages shown in an app card with ?embed=1) ----------
   Website app: ChMeetings links and our app pages replace the app page (_top), so members stay in the app.
   Phone app: it sends any link that leaves the box to a separate browser, so our pages and ChMeetings pages
   load INSIDE the box instead. ?phone=1 previews the phone behaviour. */
const EMBED = Q.has("embed");
const UA = navigator.userAgent;
const NATIVE = Q.has("phone") || /; wv\)/.test(UA) || (/iPhone|iPad|iPod/.test(UA) && !/Safari\//.test(UA));
const PARENT = (location.ancestorOrigins && location.ancestorOrigins.length ? location.ancestorOrigins[0] : "") || document.referrer || "";
const WEBAPP = EMBED && !NATIVE && /chmeetings\.com/i.test(PARENT);
const isChm = h => /^https?:\/\/[^/]*chmeetings\.com/i.test(h);
const isOwn = h => h.startsWith(CFG.site_url);
function appPage(h){              // our page -> the ChMeetings app page that shows it
  const p = h.slice(CFG.site_url.length).replace(/[?&]embed=1/, "").replace(/\?$/, "");
  const m = CFG.app_pages || {};
  return m[p] || m[p.split("?")[0]] || "";
}
function inFrame(h){              // keep embed (and phone) flags when moving between our pages
  const u = new URL(h); u.searchParams.set("embed", "1"); if (Q.has("phone")) u.searchParams.set("phone", "1"); return u.href;
}
if (EMBED) {
  document.documentElement.classList.add("embed");
  if (NATIVE) document.documentElement.classList.add("phone");
  document.addEventListener("click", e => {
    const a = e.target.closest("a[href]"); if (!a) return;
    if (/^tel:/i.test(a.href)) {   // a phone call can't start inside the box: let the tap open it on the whole app screen
      let n = a.href.slice(4).replace(/[^\d+]/g, ""); if (/^\d{10}$/.test(n)) n = "+1" + n;
      a.setAttribute("href", "tel:" + n); a.target = "_top"; a.removeAttribute("rel");
      return;                      // no preventDefault: the real tap does the navigation (allowed for user taps)
    }
    if (!/^https?:/.test(a.href) || a.hasAttribute("download")) return;
    const h = a.href;
    if (a.hasAttribute("data-top")) {   // open as a full app page, not inside this box
      const ap = isOwn(h) ? appPage(h) : h;
      if (WEBAPP) { e.preventDefault(); top.location.href = ap || h; return; }
      a.setAttribute("href", ap || h); a.target = "_top"; a.removeAttribute("rel"); return;   // phone: the real tap navigates the whole app
    }
    if (WEBAPP) {
      const ap = isOwn(h) ? appPage(h) : "";
      if (ap) { e.preventDefault(); top.location.href = ap; return; }
      a.target = isChm(h) ? "_top" : isOwn(h) ? "_self" : "_blank";
      if (isOwn(h)) { e.preventDefault(); location.href = inFrame(h); }
      return;
    }
    if (isOwn(h)) { e.preventDefault(); location.href = inFrame(h); return; }   // phone: stay in the box
    if (isChm(h)) { e.preventDefault(); location.href = h; return; }            // phone: ChMeetings page in the box
    a.target = "_blank";                                                          // YouTube, Maps, bible.com: their own apps
  }, true);
  // iPhone app: calls can't start from inside this box. Pages with a built-in call card above the box (body data-callcard) say so instead.
  if (NATIVE && /iPhone|iPad|iPod/.test(UA)) addEventListener("DOMContentLoaded", () => {
    if (!document.body.hasAttribute("data-callcard")) return;
    const fix = () => document.querySelectorAll('a[href^="tel:"]').forEach(a => { a.removeAttribute("href");
      if (a.classList.contains("btn")) { a.textContent = "Use the call button at the top"; a.classList.remove("primary"); } });
    fix(); new MutationObserver(fix).observe(document.body, {childList:true, subtree:true});
  });
  // "Back" pill after moving between our pages inside the box
  addEventListener("DOMContentLoaded", () => {
    if (!document.referrer.startsWith(CFG.site_url) || document.body.classList.contains("hub")) return;
    const b = document.createElement("button"); b.className = "backpill"; b.textContent = "‹ Back"; b.onclick = () => history.back();
    document.body.appendChild(b);
  });
}

(function(){ if (!EMBED) return; const st=document.createElement("style"); st.textContent=`
html.embed .top .logo{display:none}
html.embed .top{padding:22px 20px 8px}
html.embed .top .brand span{font-size:11.5px;letter-spacing:.18em;color:#F5C542}
html.embed .top .brand b{font-size:30px;font-weight:900;letter-spacing:-.03em;margin-top:2px}
html.embed .top.dup{display:none}
html.embed .head{padding-top:22px}
html.embed .wrap,html.embed .app{padding-bottom:120px}
.appbar{position:fixed;top:0;left:0;right:0;height:50px;display:flex;align-items:center;justify-content:center;z-index:65;font:800 16px -apple-system,Inter,Arial,sans-serif;color:#fff;
  background:rgba(6,9,20,.72);-webkit-backdrop-filter:saturate(1.6) blur(18px);backdrop-filter:saturate(1.6) blur(18px);border-bottom:1px solid rgba(255,255,255,.08);transform:translateY(-101%);transition:transform .25s ease}
.appbar.on{transform:none}
`; document.head.appendChild(st);
  addEventListener("DOMContentLoaded", () => {
    const t = (document.querySelector(".head h1")||document.querySelector(".top .brand b")||{}).textContent || document.title.split("·")[0];
    const bar = document.createElement("div"); bar.className = "appbar"; bar.textContent = t.trim(); document.body.appendChild(bar);
    addEventListener("scroll", () => bar.classList.toggle("on", scrollY > 110), {passive:true});
  });
})();
(function(){ const st=document.createElement("style"); st.textContent=".backpill{position:fixed;left:12px;top:12px;z-index:70;padding:8px 14px;border-radius:12px;background:rgba(20,26,48,.9);border:1px solid rgba(255,255,255,.12);backdrop-filter:blur(12px);color:#fff;font:750 14px -apple-system,Arial,sans-serif}"; document.head.appendChild(st); })();
