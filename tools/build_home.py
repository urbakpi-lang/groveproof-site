"""Genera la home del portale (index.html, inglese) dai testi in home_strings.py
e scrive tools/home_meta.json (titoli e descrizioni per lingua) letto da build-lang.mjs.
Uso:  python3 tools/build_home.py  &&  node tools/build-lang.mjs <cartella del sito>
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from home_strings import HOME
from dates_strings import DATES
for _l in HOME: HOME[_l].update(DATES[_l])
import legal_texts as LT  # testi rivisti dopo la revisione legale del 02/12/2026
for _l in HOME:
    for _k, _v in LT.DATES.items(): HOME[_l][_k] = _v[_l]
    for _k in ('coffee_d', 'cocoa_d', 'eu_p', 'cond', 'who', 'f4', 'note'): HOME[_l][_k] = LT.HOME[_k][_l]
    HOME[_l]['faq'] = [list(q) for q in HOME[_l]['faq']]; HOME[_l]['faq'][2][1] = LT.HOME['faq2'][_l]


ART = {
 # due chicchi di caffè con il solco
 "coffee": '<svg viewBox="0 0 200 200" aria-hidden="true"><g fill="#9E2F24"><ellipse cx="80" cy="95" rx="42" ry="58" transform="rotate(-28 80 95)"/><ellipse cx="140" cy="125" rx="34" ry="48" transform="rotate(22 140 125)" fill="#C2453A"/></g><g fill="none" stroke="#3B2418" stroke-width="6" stroke-linecap="round"><path d="M98 45 C70 75 100 110 66 148" transform="rotate(-6 80 95)"/><path d="M128 84 C150 108 124 136 150 166"/></g></svg>',
 # baccello di cacao con le coste
 "cocoa": '<svg viewBox="0 0 200 200" aria-hidden="true"><g transform="rotate(-35 105 100)"><path d="M105 18 C150 40 160 160 105 186 C50 160 60 40 105 18 Z" fill="#E2A93B"/><g fill="none" stroke="#3A2113" stroke-width="4" stroke-linecap="round" opacity=".55"><path d="M105 24 V180"/><path d="M84 34 C70 80 72 140 88 176"/><path d="M126 34 C140 80 138 140 122 176"/></g></g></svg>',
 # anelli di crescita del legno
 "wood": '<svg viewBox="0 0 200 200" aria-hidden="true"><g fill="none" stroke="#9A6B3A" stroke-width="5"><ellipse cx="105" cy="100" rx="88" ry="80"/><ellipse cx="102" cy="102" rx="68" ry="60" stroke="#C89A63"/><ellipse cx="100" cy="103" rx="49" ry="43"/><ellipse cx="98" cy="104" rx="31" ry="27" stroke="#C89A63"/><ellipse cx="97" cy="105" rx="14" ry="12"/></g><path d="M100 100 L176 58" stroke="#2E2A20" stroke-width="6" stroke-linecap="round"/></svg>',
}

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "de", "it", "fr", "es", "pl"]
E = html.escape

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="assets/favicon.svg?v=2" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png?v=2" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">
<meta name="theme-color" content="#10382A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="EUDRzy — Easy EUDR check: coffee, cocoa, wood">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://eudrzy.com/">
<meta property="og:image" content="https://eudrzy.com/assets/og-eudrzy.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/gp.css?v=20261205b">
<script src="assets/gp.js?v=20261204"></script>
<link rel="stylesheet" href="/assets/quick.css?v=20261207c">
<style>
:root{{--canopy:#10382A;--leaf:#1E6A48;--contour:#CBD7CA;--signal:#A8322A;
  --coffee:#9E2F24;--coffee-d:#3B2418;--cocoa:#C07A1C;--cocoa-d:#3A2113;--wood:#9A6B3A;--wood-d:#2E2A20}}
@media (prefers-color-scheme: dark){{:root{{--contour:#24332A;--canopy:#0B271D}}}}
.D{{font-family:"Bricolage Grotesque",system-ui,sans-serif}}
main.home{{max-width:none;padding:0}}
.in{{max-width:1120px;margin:0 auto;padding:0 clamp(18px,4vw,32px)}}
/* hero: la mappa del terreno */
.hero{{position:relative;overflow:hidden;border-bottom:1px solid var(--line)}}
.hero .topo{{position:absolute;inset:0;background:var(--contour);-webkit-mask:url(/assets/topo.svg) center/cover no-repeat;mask:url(/assets/topo.svg) center/cover no-repeat;pointer-events:none}}
.hero .in{{position:relative;display:grid;grid-template-columns:1.15fr .85fr;gap:3rem;align-items:center;padding-top:4.5rem;padding-bottom:4.5rem}}
.kick{{color:var(--leaf);font-weight:600;font-size:.95rem;margin:0 0 1rem}}
@media (prefers-color-scheme: dark){{.kick{{color:var(--accent)}}}}
.hero h1{{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-weight:800;font-size:clamp(2.4rem,4.8vw,3.9rem);line-height:1;letter-spacing:-.035em;margin:0 0 1.4rem;max-width:15ch;text-wrap:balance}}
.hero .lead{{font-size:1.12rem;line-height:1.6;color:var(--ink-soft);max-width:54ch;margin:0 0 2rem}}
.acts{{display:flex;flex-wrap:wrap;gap:.7rem}}
.btn.lg{{padding:.85rem 1.3rem;font-size:1rem;border-radius:12px}}
.plotcard{{background:var(--surface);border:1px solid var(--line);border-radius:22px;box-shadow:0 30px 60px -30px rgba(16,56,42,.35);overflow:hidden}}
.plotcard .map{{position:relative;height:250px;background:#E8EEE6}}
@media (prefers-color-scheme: dark){{.plotcard .map{{background:#17221C}}}}
.plotcard .map .topo{{position:absolute;inset:0;background:#B9C8B7;-webkit-mask:url(/assets/topo.svg) 30% 40%/240% no-repeat;mask:url(/assets/topo.svg) 30% 40%/240% no-repeat}}
@media (prefers-color-scheme: dark){{.plotcard .map .topo{{background:#2B3B31}}}}
.plotcard svg.plots{{position:absolute;inset:0;width:100%;height:100%;color:var(--ink)}}
.plotcard .cap{{position:absolute;left:14px;top:14px;background:var(--canopy);color:#fff;font-size:.75rem;font-weight:600;padding:.3rem .6rem;border-radius:8px}}
.res{{list-style:none;margin:0;padding:.6rem .9rem 1rem}}
.res li{{display:flex;align-items:center;gap:.7rem;padding:.6rem .2rem;border-bottom:1px solid var(--line);font-size:.95rem}}
.res li:last-child{{border-bottom:0}}
.res i{{width:10px;height:10px;border-radius:50%;flex:none}}
.res span.pl{{white-space:nowrap;margin-left:auto;color:var(--ink-faint);font-size:.85rem}}
/* conto alla rovescia */
.cd{{background:var(--canopy);color:#EAF3EC}}
.cd .in{{display:flex;align-items:baseline;gap:1.2rem;padding-top:1.3rem;padding-bottom:1.3rem;flex-wrap:wrap}}
.cd b{{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:2.6rem;line-height:1;font-weight:800;letter-spacing:-.02em}}
.cd span{{font-size:1.02rem;opacity:.9;max-width:60ch}}
/* sezioni */
.sec{{padding:5rem 0 0}}
.sec h2{{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-weight:700;font-size:clamp(1.8rem,3.4vw,2.6rem);letter-spacing:-.02em;line-height:1.1;margin:0 0 .8rem;max-width:22ch}}
.sec .sub{{color:var(--ink-soft);font-size:1.05rem;max-width:62ch;margin:0 0 2rem}}
/* tre materie prime: tre materiali diversi */
.cms{{display:grid;grid-template-columns:repeat(3,1fr);gap:1.2rem}}
.cm{{display:flex;flex-direction:column;border-radius:20px;overflow:hidden;text-decoration:none;color:var(--ink);background:var(--surface);border:1px solid var(--line);transition:transform .15s ease,box-shadow .15s ease}}
.cm:hover{{transform:translateY(-3px);box-shadow:0 24px 40px -28px rgba(0,0,0,.45)}}
.cm:focus-visible{{outline:3px solid var(--leaf);outline-offset:3px}}
.cm .art{{height:170px;position:relative;overflow:hidden;display:flex;align-items:flex-end;padding:1.1rem 1.3rem}}
.cm .art svg{{position:absolute;right:-10px;top:-10px;width:210px;height:210px;opacity:.95}}
.cm .art h3{{position:relative;margin:0;color:#fff;font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:2rem;font-weight:800;letter-spacing:-.02em}}
.cm .bd{{position:absolute;left:1.3rem;top:1rem;font-size:.75rem;font-weight:600;padding:.2rem .55rem;border-radius:999px;background:rgba(255,255,255,.18);color:#fff;border:1px solid rgba(255,255,255,.35)}}
.cm .tx{{padding:1.2rem 1.3rem 1.4rem;display:flex;flex-direction:column;gap:.8rem;flex:1}}
.cm .tx p{{margin:0;color:var(--ink-soft);line-height:1.55}}
.cm .dt{{font-size:.85rem;color:var(--ink-faint);margin-top:auto}}
.cm .go{{font-weight:600}}
.cm.coffee .art{{background:#2A1812}}.cm.coffee .go{{color:var(--coffee)}}
.cm.cocoa .art{{background:#6E3B1E}}.cm.cocoa .go{{color:var(--cocoa)}}
.cm.wood .art{{background:#3A3226}}.cm.wood .go{{color:var(--wood)}}
@media (prefers-color-scheme: dark){{.cm.coffee .go{{color:#E0806F}}.cm.cocoa .go{{color:#E3A54F}}.cm.wood .go{{color:#CFA170}}}}
.other{{color:var(--ink-faint);font-size:.9rem;margin-top:1rem}}
/* regole */
.eu{{display:grid;grid-template-columns:1fr 1fr;gap:2.5rem}}
.eu h3{{font-size:1.15rem;margin:0 0 .8rem}}
.eu ol,.eu ul{{margin:0;padding:0;list-style:none;display:grid;gap:.9rem}}
.eu li{{padding-left:1rem;border-left:3px solid var(--leaf);color:var(--ink-soft);line-height:1.55}}
.eu ul li{{border-left-color:var(--line-strong)}}
/* linea del tempo */
.tl-p{{max-width:44rem;color:var(--ink-soft);margin:.2rem 0 0;font-size:1.05rem}}
.dts{{display:grid;grid-template-columns:repeat(3,1fr);gap:1.1rem;margin-top:1.6rem;align-items:stretch}}
.dt{{position:relative;background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:1.4rem 1.4rem 1.3rem;display:flex;flex-direction:column}}
.dt .k{{font-size:.82rem;font-weight:600;color:var(--leaf);margin:0 0 .5rem}}
.dt .d{{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:2.4rem;line-height:1;letter-spacing:-.02em;font-weight:750;color:var(--canopy);margin:0 0 .7rem;font-variant-numeric:tabular-nums}}
.dt h3{{font-size:1.15rem;line-height:1.25;margin:0 0 .8rem}}
.dt ul{{margin:0;padding:0;list-style:none;display:grid;gap:.6rem}}
.dt li{{position:relative;padding-left:1rem;color:var(--ink-soft);line-height:1.5;font-size:.95rem}}
.dt li::before{{content:"";position:absolute;left:0;top:.6em;width:6px;height:6px;border-radius:50%;background:var(--leaf)}}
.dt.ref{{background:transparent;border-style:dashed}}
.dt.ref .d{{color:var(--ink-soft)}}
.dt.now{{background:var(--canopy);border-color:var(--canopy);color:#EEF3EE;box-shadow:0 18px 40px -24px rgba(16,56,42,.7)}}
.dt.now .k{{color:#8FD3AE}}.dt.now .d,.dt.now h3{{color:#fff}}.dt.now li{{color:#C9D8CE}}.dt.now li::before{{background:#F0B44C}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) .dt:not(.now) .k{{color:var(--accent-ink)}}}}
:root[data-theme="dark"] .dt:not(.now) .k{{color:var(--accent-ink)}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) .dt:not(.now) .d{{color:var(--ink)}}}}
:root[data-theme="dark"] .dt:not(.now) .d{{color:var(--ink)}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) .dt.ref .d{{color:var(--ink-soft)}}}}
:root[data-theme="dark"] .dt.ref .d{{color:var(--ink-soft)}}
.dt .nx{{position:absolute;top:-.75rem;right:1.1rem;background:#F0B44C;color:#10382A;font-weight:700;font-size:.78rem;border-radius:999px;padding:.25rem .7rem}}
.fine{{margin-top:1.4rem;color:var(--ink-faint);font-size:.92rem}}
/* come funziona: una sequenza vera */
.steps{{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border-top:1px solid var(--line)}}
.steps div{{padding:1.4rem 1.2rem 0 0}}
.steps .n{{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-weight:800;font-size:2.2rem;color:var(--leaf);line-height:1}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) .steps .n{{color:var(--accent-ink)}}}}
:root[data-theme="dark"] .steps .n{{color:var(--accent-ink)}}
.steps h3{{margin:.6rem 0 .4rem;font-size:1.05rem}}.steps p{{margin:0;color:var(--ink-soft);line-height:1.5;font-size:.95rem}}
/* domande */
.faq{{display:grid;grid-template-columns:1fr 1.4fr;gap:0 2rem;margin:0}}
.faq dt{{font-weight:600;padding:1.1rem 0;border-top:1px solid var(--line)}}
.faq dd{{margin:0;padding:1.1rem 0;border-top:1px solid var(--line);color:var(--ink-soft);line-height:1.55}}
.note{{color:var(--ink-faint);font-size:.82rem;margin-top:1rem}}
/* fascia finale */
.band{{position:relative;overflow:hidden;background:var(--canopy);color:#EAF3EC;margin-top:5rem}}
.band .topo{{position:absolute;inset:0;background:#1D5440;-webkit-mask:url(/assets/topo.svg) center/cover no-repeat;mask:url(/assets/topo.svg) center/cover no-repeat}}
.band .in{{position:relative;padding-top:4rem;padding-bottom:4rem}}
.band h2{{color:#fff;margin:0 0 .6rem;font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:clamp(1.8rem,3.4vw,2.6rem);letter-spacing:-.02em}}
.band p{{margin:0 0 1.6rem;max-width:56ch;opacity:.9}}
.band .btn{{background:#fff;color:var(--canopy)}}
@media (max-width:900px){{.hero .in{{grid-template-columns:1fr;padding-top:3rem;padding-bottom:3rem}}.cms,.eu,.dts,.faq{{grid-template-columns:1fr}}.steps{{grid-template-columns:1fr 1fr;gap:1rem}}.tl::before{{display:none}}.tl div::before{{display:none}}.tl{{padding-top:0}}.faq dd{{border-top:0;padding-top:0}}}}
@media (prefers-reduced-motion: reduce){{.cm{{transition:none}}.cm:hover{{transform:none}}}}
</style>
<script type="application/ld+json" id="ld-faq">{ld}</script>
</head>
<body>
<nav class="top" id="gpnav"></nav>
<main class="home">
  <header class="hero">
    <div class="topo"></div>
    <div class="in">
      <div>
        <p class="kick" data-t="eye">{eye}</p>
        <h1 data-t="h">{h}</h1>
        <p class="lead" data-t="p">{p}</p>
        <div class="acts"><a class="btn lg" href="#choose" data-t="cta1">{cta1}</a><a class="btn lg ghost" href="#eudr" data-t="cta2">{cta2}</a></div>
      </div>
      <figure class="plotcard qc" id="qc">
        <div class="map" id="qcMapBox">
          <div class="topo"></div>
          <svg class="plots" viewBox="0 0 400 250" aria-hidden="true">
            <path d="M52 82 L98 50 L156 58 L172 112 L140 146 L80 152 Z" fill="rgba(30,106,72,.22)" stroke="#1E6A48" stroke-width="2.5" stroke-linejoin="round"/>
            <path d="M204 100 L248 70 L312 84 L330 140 L290 180 L226 170 Z" fill="rgba(168,50,42,.2)" stroke="#A8322A" stroke-width="2.5" stroke-linejoin="round"/>
            <path d="M112 176 L150 160 L204 170 L210 214 L170 234 L122 224 Z" fill="rgba(30,106,72,.22)" stroke="#1E6A48" stroke-width="2.5" stroke-linejoin="round"/>
            <g font-family="Bricolage Grotesque, system-ui" font-weight="800" font-size="20" fill="currentColor"><text x="104" y="108">A</text><text x="262" y="132">B</text><text x="156" y="205">C</text></g>
          </svg>
          <div class="lmap" id="qcMap"></div>
          <div class="qbusy" id="qcBusy" hidden aria-live="polite"><b id="qcBusyN"></b><span id="qcBusyL"></span><div class="qbar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span id="qcBusyBar"></span></div></div>
          <figcaption class="cap" data-q="title">Check your plots now</figcaption>
        </div>
        <div class="qbody">
          <div id="qcIdle">
            <p class="qsub" data-q="sub">Drop a file here or paste coordinates. Results in about a minute.</p>
            <div class="qcom" role="group"><span data-q="com">Product</span><button type="button" data-c="coffee" aria-pressed="true" data-q="coffee">Coffee</button><button type="button" data-c="cocoa" aria-pressed="false" data-q="cocoa">Cocoa</button><button type="button" data-c="wood" aria-pressed="false" data-q="wood">Wood</button></div>
            <div class="qacts"><button type="button" class="btn" id="qcPick" data-q="choose">Choose file</button><button type="button" class="btn ghost" id="qcPasteBtn" data-q="paste">Paste coordinates</button><button type="button" class="qlink" id="qcEx" data-q="example">Try an example</button></div>
            <input type="file" id="qcFile" hidden accept=".geojson,.json,.kml,.csv,.txt,.xlsx">
            <p class="qfmt" data-q="formats">GeoJSON, KML, CSV or Excel. The file is read in your browser; only the plots go to the satellite check.</p>
          </div>
          <div id="qcPaste" class="hide">
            <label for="qcTxt"><h3 data-q="p_h">Paste coordinates</h3></label>
            <p class="qhelp" data-q="p_help"></p>
            <textarea id="qcTxt" data-qp="p_ph" spellcheck="false"></textarea>
            <div class="qacts"><button type="button" class="btn" id="qcPasteGo" data-q="p_go">Check</button><button type="button" class="btn ghost" id="qcPasteNo" data-q="cancel">Cancel</button></div>
          </div>
          <div id="qcWork" class="hide" aria-live="polite">
            <ol class="qsteps"><li id="qs1"><span class="l"></span><span class="d"></span></li><li id="qs2"><span class="l"></span><span class="d"></span></li></ol>
            <div id="qcWorkErr"></div>
          </div>
          <div id="qcRes" class="hide">
            <ul class="res" id="qcList"></ul>
            <div class="qacts"><a class="btn sm" href="#qres" data-q="res_all">Full table and downloads</a><button type="button" class="btn sm ghost" id="qcAgain" data-q="res_new">Check another file</button></div>
          </div>
          <div id="qcQuota" class="hide">
            <h3 id="qcQuotaH"></h3>
            <p class="qsub" data-q="quota_p"></p>
            <div class="qacts"><a class="btn" href="/app.html" data-q="quota_btn">Create a free account</a><button type="button" class="btn ghost" id="qcQuotaBack" data-q="cancel">Cancel</button></div>
            <p class="qfmt" data-q="quota_when"></p>
          </div>
          <p class="qquota" id="qcQuota1" aria-live="polite"></p>
        </div>
        <div class="qdrop" aria-hidden="true"><span data-q="drop">Drop the file to check it</span></div>
      </figure>
    </div>
  </header>

  <section class="qres hide" id="qres"><div class="in">
    <div class="qhead"><h2 data-q="t_h">All plots</h2><div class="qsum" id="qSum"></div></div>
    <div class="qdl"><button type="button" class="btn" id="qGeo"></button><button type="button" class="btn ghost" id="qCsv" data-q="dl_csv"></button><button type="button" class="btn ghost" id="qPdf" data-q="dl_pdf"></button><span class="faint" id="qPdfMsg" aria-live="polite"></span></div>
    <p class="faint"><span data-q="geo_note"></span> <a href="/geojson-validator.html" data-q="validator"></a>.</p>
    <div class="scroll"><table class="t qt"><thead><tr><th>#</th><th data-q="t_plot"></th><th data-q="t_country"></th><th data-q="t_area"></th><th data-q="t_type"></th><th data-q="t_file"></th><th data-q="t_sat"></th></tr></thead><tbody id="qBody"></tbody></table></div>
    <p class="faint" data-q="disc"></p>
  </div></section>

  <dialog class="qcmp" id="qcCmp" aria-labelledby="qcCmpT">
    <div class="qcmp-h"><div><p class="faint" data-q="cmp_h"></p><h3 id="qcCmpT"></h3><div id="qcCmpV"></div></div><button type="button" class="btn sm ghost" id="qcCmpX" data-q="close">Close</button></div>
    <div class="qcw" id="qcCmpWrap">
      <img id="qcImgA" alt=""><img id="qcImgB" class="b" alt="">
      <span class="tag l" id="qcDateB"></span><span class="tag r" id="qcDateA"></span>
      <div class="bar"></div>
      <input type="range" id="qcSlider" min="0" max="100" value="50"><span class="ring"></span>
      <div class="spin"></div>
    </div>
    <div class="qnotes"><p class="faint" id="qcCmpMsg"></p><p class="faint" data-q="cmp_tip"></p><p class="faint" data-q="cmp_note"></p><p class="faint">Contains modified Copernicus Sentinel data (Sentinel-2 L2A, Element 84 Earth Search).</p></div>
  </dialog>

  <div class="cd" id="cd"><div class="in"><b id="cdN">28</b><span id="cdL" data-t="cd_label">{cd_label}</span><span id="cdDone" hidden data-t="cd_done">{cd_done}</span></div></div>

  <section class="sec" id="choose"><div class="in">
    <h2 data-t="ch_h">{ch_h}</h2>
    <p class="sub" data-t="ch_p">{ch_p}</p>
    <div class="cms">
      <a class="cm coffee" href="coffee.html">
        <div class="art">{art_coffee}<h3 data-t="coffee_t">{coffee_t}</h3><span class="bd" data-t="badge_ready">{badge_ready}</span></div>
        <div class="tx"><p data-t="coffee_p">{coffee_p}</p><span class="dt" data-t="coffee_d">{coffee_d}</span><span class="go" data-t="coffee_b">{coffee_b}</span></div>
      </a>
      <a class="cm cocoa" href="cocoa.html">
        <div class="art">{art_cocoa}<h3 data-t="cocoa_t">{cocoa_t}</h3><span class="bd" data-t="badge_new">{badge_new}</span></div>
        <div class="tx"><p data-t="cocoa_p">{cocoa_p}</p><span class="dt" data-t="cocoa_d">{cocoa_d}</span><span class="go" data-t="cocoa_b">{cocoa_b}</span></div>
      </a>
      <a class="cm wood" href="wood.html">
        <div class="art">{art_wood}<h3 data-t="wood_t">{wood_t}</h3><span class="bd" data-t="badge_new">{badge_new}</span></div>
        <div class="tx"><p data-t="wood_p">{wood_p}</p><span class="dt" data-t="wood_d">{wood_d}</span><span class="go" data-t="wood_b">{wood_b}</span></div>
      </a>
    </div>
    <p class="other" data-t="other_p">{other_p}</p>
  </div></section>

  <section class="sec" id="eudr"><div class="in">
    <h2 data-t="cta2">{cta2}</h2>
    <p class="sub" data-t="eu_p">{eu_p}</p>
    <div class="eu">
      <div><h3 data-t="cond_h">{cond_h}</h3><ol data-tl="cond">{cond}</ol></div>
      <div><h3 data-t="who_h">{who_h}</h3><ul data-tl="who">{who}</ul></div>
    </div>
  </div></section>

  <section class="sec" id="dates"><div class="in">
    <h2 data-t="tl_h">{tl_h}</h2>
    <p class="tl-p" data-t="tl_p">{tl_p}</p>
    <div class="dts">
      <article class="dt ref"><p class="k" data-t="dk0">{dk0}</p><p class="d">31/12/2020</p><h3 data-t="dh0">{dh0}</h3><ul data-tl="dl0">{dl0}</ul></article>
      <article class="dt now"><span class="nx" data-t="d_next">{d_next}</span><p class="k" data-t="dk1">{dk1}</p><p class="d">30/12/2026</p><h3 data-t="dh1">{dh1}</h3><ul data-tl="dl1">{dl1}</ul></article>
      <article class="dt later"><p class="k" data-t="dk2">{dk2}</p><p class="d">30/06/2027</p><h3 data-t="dh2">{dh2}</h3><ul data-tl="dl2">{dl2}</ul></article>
    </div>
    <p class="fine" data-t="f4">{f4}</p>
  </div></section>

  <section class="sec" id="how"><div class="in">
    <h2 data-t="how_h">{how_h}</h2>
    <div class="steps">
      <div><span class="n">1</span><h3 data-t="s1h">{s1h}</h3><p data-t="s1p">{s1p}</p></div>
      <div><span class="n">2</span><h3 data-t="s2h">{s2h}</h3><p data-t="s2p">{s2p}</p></div>
      <div><span class="n">3</span><h3 data-t="s3h">{s3h}</h3><p data-t="s3p">{s3p}</p></div>
      <div><span class="n">4</span><h3 data-t="s4h">{s4h}</h3><p data-t="s4p">{s4p}</p></div>
    </div>
  </div></section>

  <section class="sec" id="faqs"><div class="in">
    <h2 data-t="faq_h">{faq_h}</h2>
    <dl class="faq" id="faq">{faq}</dl>
    <p class="note" data-t="note">{note}</p>
  </div></section>

  <section class="band"><div class="topo"></div><div class="in">
    <h2 data-t="band_h">{band_h}</h2>
    <p data-t="band_p">{band_p}</p>
    <a class="btn lg" href="#choose" data-t="cta1">{cta1}</a>
  </div></section>
</main>
<footer class="ft" id="gpfoot"></footer>
<script>
GP.strings = {strings};
(function(){{
  var esc=GP.esc, t=GP.t;
  function countdown(){{
    var d=Math.ceil((Date.UTC(2026,11,30)-Date.now())/864e5), n=document.getElementById("cdN");
    if(d>0){{ n.textContent=d; }} else {{ n.hidden=true; document.getElementById("cdL").hidden=true; document.getElementById("cdDone").hidden=false; }}
  }}
  function render(){{ GP.applyI18n();
    document.querySelectorAll("[data-tl]").forEach(function(el){{ var v=t(el.getAttribute("data-tl")); if(Array.isArray(v)) el.innerHTML=v.map(function(x){{ return "<li>"+esc(x)+"</li>"; }}).join(""); }});
    document.getElementById("faq").innerHTML=t("faq").map(function(q){{ return "<dt>"+esc(q[0])+"</dt><dd>"+esc(q[1])+"</dd>"; }}).join("");
    countdown(); }}
  GP.onLang=function(){{ GP.nav(); render(); }};
  GP.nav(); render();
}})();
</script>
<script src="/assets/geojson-tool.js"></script>
<script src="/assets/gjmsg.js?v=20261207"></script>
<script src="/assets/xlsx-lite.js?v=20261207"></script>
<script src="/assets/tables.js?v=20261207"></script>
<script src="/assets/stream.js?v=20261207"></script>
<script src="/assets/quick.js?v=20261207c"></script>
</body>
</html>
"""

strings = {l: {k: v for k, v in HOME[l].items() if k != "meta"} for l in LANGS}
en = strings["en"]
ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in en["faq"]]}, ensure_ascii=False)
vals = {k: E(v) for k, v in en.items() if isinstance(v, str)}
vals.update(art_coffee=ART["coffee"], art_cocoa=ART["cocoa"], art_wood=ART["wood"])
vals.update(title=E(HOME["en"]["meta"][0]), desc=E(HOME["en"]["meta"][1]), ld=ld.replace("</", "<\\/"),
            dl0="".join("<li>%s</li>" % E(x) for x in en["dl0"]), dl1="".join("<li>%s</li>" % E(x) for x in en["dl1"]), dl2="".join("<li>%s</li>" % E(x) for x in en["dl2"]),
            cond="".join("<li>%s</li>" % E(x) for x in en["cond"]), who="".join("<li>%s</li>" % E(x) for x in en["who"]),
            faq="".join("<dt>%s</dt><dd>%s</dd>" % (E(q), E(a)) for q, a in en["faq"]),
            strings=json.dumps(strings, ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(TEMPLATE.format(**vals))
json.dump({"index.html": {l: HOME[l]["meta"] for l in LANGS if l != "en"}}, open(os.path.join(SITE, "tools", "home_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok index.html")
