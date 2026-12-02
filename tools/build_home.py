"""Genera la home del portale (index.html, inglese) dai testi in home_strings.py
e scrive tools/home_meta.json (titoli e descrizioni per lingua) letto da build-lang.mjs.
Uso:  python3 tools/build_home.py  &&  node tools/build-lang.mjs <cartella del sito>
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from home_strings import HOME

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "de", "it", "fr", "es", "pl"]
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
<meta property="og:url" content="https://eudrzy.com/">
<meta property="og:image" content="https://eudrzy.com/assets/og-2026-12.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/gp.css?v=20261201">
<script src="assets/gp.js"></script>
<style>
.hh{{padding:3rem 0 1.5rem;max-width:860px}}
.hh .eye{{text-transform:uppercase;letter-spacing:.06em;font-size:.75rem;color:var(--accent);font-weight:600;margin:0 0 .6rem}}
.hh h1{{font-size:clamp(2rem,4.6vw,3.2rem);line-height:1.08;margin:0 0 1rem}}
.hh p{{font-size:1.08rem;color:var(--ink-soft);margin:0 0 1.4rem}}
.sec{{margin-top:3rem}}.sec>.eye{{text-transform:uppercase;letter-spacing:.06em;font-size:.72rem;color:var(--ink-faint);margin:0 0 .3rem}}
.sec>h2{{margin:0 0 .6rem;font-size:clamp(1.5rem,3vw,2rem)}}
.cm{{display:flex;flex-direction:column;gap:.6rem;border-top:5px solid var(--accent);text-decoration:none;color:inherit;transition:transform .12s}}
.cm:hover{{transform:translateY(-2px)}}
.cm.coffee{{border-top-color:#6B4226}}.cm.cocoa{{border-top-color:#8A5A3B}}.cm.wood{{border-top-color:#2E7D52}}
.cm h3{{margin:0;font-size:1.4rem;display:flex;gap:.5rem;align-items:center}}
.cm .bd{{font-size:.68rem;font-weight:600;text-transform:uppercase;letter-spacing:.05em;padding:.15rem .45rem;border-radius:6px;background:var(--accent-soft,#e6f2eb);color:var(--accent)}}
.cm .dt{{font-size:.8rem;color:var(--ink-faint);margin-top:auto}}
.cm .btn{{align-self:flex-start}}
.ul li{{margin:.4rem 0}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem}}
.facts .big{{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-weight:700;font-size:2rem;color:var(--accent)}}
.facts p{{margin:.2rem 0 0;color:var(--ink-soft);font-size:.92rem}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:1rem}}
.steps .n{{font-family:"IBM Plex Mono",monospace;color:var(--accent);font-size:.8rem}}
.steps h3{{margin:.2rem 0 .3rem;font-size:1.05rem}}.steps p{{margin:0;color:var(--ink-soft);font-size:.92rem}}
.grid>.card+.card,.facts>.card+.card,.steps>.card+.card{{margin-top:0}}
.faq dt{{font-weight:600;margin-top:1rem}}.faq dd{{margin:.25rem 0 0;color:var(--ink-soft)}}
</style>
<script type="application/ld+json" id="ld-faq">{ld}</script>
</head>
<body>
<nav class="top" id="gpnav"></nav>
<main class="wrap">
  <header class="hh">
    <p class="eye" data-t="eye">{eye}</p>
    <h1 data-t="h">{h}</h1>
    <p data-t="p">{p}</p>
    <div class="row" style="gap:.6rem"><a class="btn" href="#choose" data-t="cta1">{cta1}</a><a class="btn ghost" href="#eudr" data-t="cta2">{cta2}</a></div>
  </header>

  <section class="sec" id="choose">
    <h2 data-t="ch_h">{ch_h}</h2>
    <p class="muted" data-t="ch_p">{ch_p}</p>
    <div class="grid g3" style="margin-top:1rem">
      <a class="card cm coffee" href="coffee.html"><h3><span data-t="coffee_t">{coffee_t}</span><span class="bd" data-t="badge_ready">{badge_ready}</span></h3><p class="muted" data-t="coffee_p">{coffee_p}</p><span class="dt" data-t="coffee_d">{coffee_d}</span><span class="btn" data-t="coffee_b">{coffee_b}</span></a>
      <a class="card cm cocoa" href="cocoa.html"><h3><span data-t="cocoa_t">{cocoa_t}</span><span class="bd" data-t="badge_new">{badge_new}</span></h3><p class="muted" data-t="cocoa_p">{cocoa_p}</p><span class="dt" data-t="cocoa_d">{cocoa_d}</span><span class="btn" data-t="cocoa_b">{cocoa_b}</span></a>
      <a class="card cm wood" href="wood.html"><h3><span data-t="wood_t">{wood_t}</span><span class="bd" data-t="badge_new">{badge_new}</span></h3><p class="muted" data-t="wood_p">{wood_p}</p><span class="dt" data-t="wood_d">{wood_d}</span><span class="btn" data-t="wood_b">{wood_b}</span></a>
    </div>
    <p class="faint" style="font-size:.85rem;margin-top:.8rem" data-t="other_p">{other_p}</p>
  </section>

  <section class="sec" id="eudr">
    <p class="eye" data-t="eu_eye">{eu_eye}</p>
    <h2 data-t="eu_h">{eu_h}</h2>
    <p class="muted" style="max-width:820px" data-t="eu_p">{eu_p}</p>
    <div class="grid g2" style="margin-top:1rem">
      <div class="card"><h3 data-t="cond_h">{cond_h}</h3><ol class="ul muted" data-tl="cond">{cond}</ol></div>
      <div class="card"><h3 data-t="who_h">{who_h}</h3><ul class="ul muted" data-tl="who">{who}</ul></div>
    </div>
    <h3 style="margin-top:1.6rem" data-t="when_h">{when_h}</h3>
    <div class="facts">
      <div class="card"><div class="big">30/12/26</div><p data-t="f1">{f1}</p></div>
      <div class="card"><div class="big">30/06/27</div><p data-t="f2">{f2}</p></div>
      <div class="card"><div class="big">2020</div><p data-t="f3">{f3}</p></div>
      <div class="card"><div class="big">4%</div><p data-t="f4">{f4}</p></div>
    </div>
  </section>

  <section class="sec" id="how">
    <p class="eye" data-t="how_eye">{how_eye}</p>
    <h2 data-t="how_h">{how_h}</h2>
    <div class="steps" style="margin-top:1rem">
      <div class="card"><div class="n">01</div><h3 data-t="s1h">{s1h}</h3><p data-t="s1p">{s1p}</p></div>
      <div class="card"><div class="n">02</div><h3 data-t="s2h">{s2h}</h3><p data-t="s2p">{s2p}</p></div>
      <div class="card"><div class="n">03</div><h3 data-t="s3h">{s3h}</h3><p data-t="s3p">{s3p}</p></div>
      <div class="card"><div class="n">04</div><h3 data-t="s4h">{s4h}</h3><p data-t="s4p">{s4p}</p></div>
    </div>
    <p style="margin-top:1.2rem"><a class="btn" href="#choose" data-t="cta1">{cta1}</a></p>
  </section>

  <section class="sec" id="faqs">
    <h2 data-t="faq_h">{faq_h}</h2>
    <div class="card"><dl class="faq" id="faq">{faq}</dl></div>
    <p class="faint" style="font-size:.8rem;margin-top:.8rem" data-t="note">{note}</p>
  </section>
</main>
<footer class="ft" id="gpfoot"></footer>
<script>
GP.strings = {strings};
(function(){{
  var esc=GP.esc, t=GP.t;
  function render(){{ GP.applyI18n();
    document.querySelectorAll("[data-tl]").forEach(function(el){{ var v=t(el.getAttribute("data-tl")); if(Array.isArray(v)) el.innerHTML=v.map(function(x){{ return "<li>"+esc(x)+"</li>"; }}).join(""); }});
    document.getElementById("faq").innerHTML=t("faq").map(function(q){{ return "<dt>"+esc(q[0])+"</dt><dd>"+esc(q[1])+"</dd>"; }}).join(""); }}
  GP.onLang=function(){{ GP.nav(); render(); }};
  GP.nav(); render();
}})();
</script>
</body>
</html>
"""

strings = {l: {k: v for k, v in HOME[l].items() if k != "meta"} for l in LANGS}
en = strings["en"]
ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in en["faq"]]}, ensure_ascii=False)
vals = {k: E(v) for k, v in en.items() if isinstance(v, str)}
vals.update(title=E(HOME["en"]["meta"][0]), desc=E(HOME["en"]["meta"][1]), ld=ld.replace("</", "<\\/"),
            cond="".join("<li>%s</li>" % E(x) for x in en["cond"]), who="".join("<li>%s</li>" % E(x) for x in en["who"]),
            faq="".join("<dt>%s</dt><dd>%s</dd>" % (E(q), E(a)) for q, a in en["faq"]),
            strings=json.dumps(strings, ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(TEMPLATE.format(**vals))
json.dump({"index.html": {l: HOME[l]["meta"] for l in LANGS if l != "en"}}, open(os.path.join(SITE, "tools", "home_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok index.html")
