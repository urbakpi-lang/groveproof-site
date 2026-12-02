"""Genera le pagine inglesi per materia prima (cocoa.html, wood.html) dai testi in commodity_strings.py
e scrive tools/commodity_meta.json (titoli e descrizioni per lingua) letto da build-lang.mjs.
Uso:  python3 tools/build_commodity.py  &&  node tools/build-lang.mjs <cartella del sito>
"""
import html, json, os
from commodity_strings import COMMON, COCOA, WOOD

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "de", "it", "fr", "es", "pl"]
PAGES = {"cocoa.html": ("cocoa", COCOA), "wood.html": ("wood", WOOD)}
E = html.escape

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<meta name="theme-color" content="#2E7D52">
<meta property="og:type" content="website">
<meta property="og:site_name" content="EUDRzy — Easy EUDR check: coffee, cocoa, wood">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://eudrzy.com/{page}">
<meta property="og:image" content="https://eudrzy.com/assets/og-2026-12.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/gp.css?v=20261201">
<script src="assets/gp.js"></script>
<style>.chips{{display:flex;flex-wrap:wrap;gap:.4rem;align-items:center;font-size:.85rem;margin:0 0 1rem}}
.chips a{{border:1px solid var(--line-strong);border-radius:999px;padding:.2rem .75rem;text-decoration:none;color:var(--ink)}}
.chips a[aria-current]{{background:var(--accent);border-color:var(--accent);color:#fff}}
.eye{{text-transform:uppercase;letter-spacing:.05em;font-size:.75rem;margin:0 0 .3rem}}
.ul li{{margin:.35rem 0}}.faq dt{{font-weight:600;margin-top:1rem}}.faq dd{{margin:.25rem 0 0;color:var(--ink-soft)}}</style>
<script type="application/ld+json" id="ld-faq">{ld}</script>
</head>
<body>
<nav class="top" id="gpnav"></nav>
<main class="wrap" style="padding-top:2.2rem">
  <p class="chips"><span class="faint" data-t="c_lbl">{c_lbl}</span><a href="index.html" data-t="c_coffee">{c_coffee}</a><a href="cocoa.html"{cur_cocoa} data-t="c_cocoa">{c_cocoa}</a><a href="wood.html"{cur_wood} data-t="c_wood">{c_wood}</a></p>
  <p class="eye faint" data-t="eye">{eye}</p>
  <h1 data-t="h">{h}</h1>
  <p class="muted" style="max-width:760px" data-t="p">{p}</p>
  <div class="row" style="gap:.6rem;margin-top:1rem"><a class="btn" href="index.html#tool" data-t="cta">{cta}</a><a class="btn ghost" href="#form" data-t="cta2">{cta2}</a></div>
  <div class="grid g2" style="margin-top:1.4rem">
    <div class="card"><h3 data-t="req_h">{req_h}</h3><ul class="ul muted" data-tl="req">{req}</ul></div>
    <div class="card"><h3 data-t="dates_h">{dates_h}</h3><ul class="ul muted" data-tl="dates">{dates}</ul></div>
  </div>
  <div class="card" style="margin-top:1rem"><h3 data-t="today_h">{today_h}</h3><ul class="ul muted" data-tlh="today">{today}</ul><p class="faint" data-t="note">{note}</p></div>
  <div class="card"><h3 data-t="next_h">{next_h}</h3><ul class="ul muted" data-tl="next">{next}</ul></div>
  <div class="card"><h3 data-t="faq_h">{faq_h}</h3><dl class="faq" id="faq">{faq}</dl></div>
  <div class="card" id="form">
    <h3 data-t="form_h">{form_h}</h3>
    <p class="muted" data-t="form_p">{form_p}</p>
    <form id="lf" autocomplete="on">
      <div class="grid g2" style="gap:0 .8rem">
        <div><label class="f">Email</label><input class="i" name="email" type="email" required></div>
        <div><label class="f" data-t="company">{company}</label><input class="i" name="company" required></div>
        <div><label class="f" data-t="role">{role}</label><select class="i" name="kind"><option value="{key}-1" data-t="r1">{r1}</option><option value="{key}-2" data-t="r2">{r2}</option><option value="{key}-3" data-t="r3">{r3}</option><option value="{key}-other" data-t="r_other">{r_other}</option></select></div>
      </div>
      <label class="f" data-t="msg">{msg}</label><textarea class="i" name="message" rows="3"></textarea>
      <div class="row" style="margin-top:.8rem"><button class="btn" data-t="send">{send}</button><span class="faint" data-th="consent">{consent}</span></div>
    </form>
    <div id="lmsg"></div>
  </div>
</main>
<footer class="ft" id="gpfoot"></footer>
<script>
GP.strings = {strings};
(function(){{
  var esc=GP.esc, t=GP.t;
  function list(sel, h){{ document.querySelectorAll(sel).forEach(function(el){{ var v=t(el.getAttribute(h?"data-tlh":"data-tl")); if(Array.isArray(v)) el.innerHTML=v.map(function(x){{ return "<li>"+(h?x:esc(x))+"</li>"; }}).join(""); }}); }}
  function render(){{ GP.applyI18n(); list("[data-tl]",false); list("[data-tlh]",true);
    document.getElementById("faq").innerHTML=t("faq").map(function(q){{ return "<dt>"+esc(q[0])+"</dt><dd>"+esc(q[1])+"</dd>"; }}).join(""); }}
  document.getElementById("lf").onsubmit=async function(e){{ e.preventDefault(); var f=this, m=document.getElementById("lmsg");
    try{{ await GP.api("/leads",{{method:"POST",body:{{email:f.elements.email.value,company:f.elements.company.value,kind:f.elements.kind.value,source:"{key}-page",message:f.elements.message.value}}}}); m.innerHTML='<div class="notice ok">'+esc(t("thanks"))+'</div>'; f.reset(); }}
    catch(err){{ m.innerHTML='<div class="notice err">'+esc(err.message)+'</div>'; }} }};
  GP.onLang=function(){{ GP.nav(); render(); }};
  GP.nav(); render();
}})();
</script>
</body>
</html>
"""

meta_out = {}
for page, (key, S) in PAGES.items():
    strings = {}
    for l in LANGS:
        d = dict(COMMON[l]); d.update({k: v for k, v in S[l].items() if k != "meta"})
        strings[l] = d
    en = strings["en"]
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in en["faq"]]}, ensure_ascii=False)
    vals = {k: E(v) for k, v in en.items() if isinstance(v, str)}
    vals["consent"] = en["consent"]
    vals.update(
        title=E(S["en"]["meta"][0]), desc=E(S["en"]["meta"][1]), page=page, key=key, ld=ld.replace("</", "<\\/"),
        cur_cocoa=' aria-current="page"' if key == "cocoa" else "", cur_wood=' aria-current="page"' if key == "wood" else "",
        req="".join("<li>%s</li>" % E(x) for x in en["req"]), dates="".join("<li>%s</li>" % E(x) for x in en["dates"]),
        today="".join("<li>%s</li>" % x for x in en["today"]), next="".join("<li>%s</li>" % E(x) for x in en["next"]),
        faq="".join("<dt>%s</dt><dd>%s</dd>" % (E(q), E(a)) for q, a in en["faq"]),
        strings=json.dumps(strings, ensure_ascii=False).replace("</", "<\\/"))
    open(os.path.join(SITE, page), "w", encoding="utf-8").write(TEMPLATE.format(**vals))
    meta_out[page] = {l: S[l]["meta"] for l in LANGS if l != "en"}
    print("ok", page)

json.dump(meta_out, open(os.path.join(SITE, "tools", "commodity_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
