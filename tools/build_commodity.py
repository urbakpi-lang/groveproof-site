"""Genera le pagine complete per cacao e legno (cocoa.html, wood.html) a partire dalla pagina del caffè (coffee.html).

Stessa verifica satellitare, quiz, registro, metodo; cambiano solo i testi legati alla materia prima
(tools/commodity_page_strings.py), più una sezione «cosa chiede l'EUDR» e il modulo «partecipa al pilota»
(testi in tools/commodity_strings.py). Scrive anche tools/commodity_meta.json (titoli per lingua) per build-lang.mjs.

Uso:  python3 tools/build_commodity.py  &&  node tools/build-lang.mjs <cartella del sito>
Va rilanciato ogni volta che cambia coffee.html.
"""
import html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commodity_strings import COMMON, COCOA, WOOD
from commodity_page_strings import OVR, SRC_TPL, COUNTRY
import legal_texts as LT  # testi rivisti dopo la revisione legale del 02/12/2026
for _l in LT.L6:
    COCOA[_l]['dates'] = LT.COCOA_DATES[_l]
    COCOA[_l]['req'][0] = LT.COCOA_REQ0[_l]; COCOA[_l]['req'][3] = LT.COCOA_REQ3[_l]; COCOA[_l]['req'][4] = LT.COCOA_REQ4[_l]
    WOOD[_l]['req'][0] = LT.WOOD_REQ0[_l]; WOOD[_l]['req'][3] = LT.WOOD_REQ3[_l]
    WOOD[_l]['dates'][1] = LT.WOOD_DATES1[_l]
    WOOD[_l]['faq'] = [list(q) for q in WOOD[_l]['faq']]; WOOD[_l]['faq'][0][1] = LT.WOOD_FAQ0[_l]
    OVR['wood'][_l]['f1'] = LT.WOOD_F1[_l]

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(SITE, "tools")
LANGS = ["en", "de", "it", "fr", "es", "pl"]
E = html.escape
SRC = os.path.join(SITE, "coffee.html")


def literal(src_text, marker):
    tmp = os.path.join(TOOLS, ".tmp_src.html")
    open(tmp, "w", encoding="utf-8").write(src_text)
    try:
        out = subprocess.run(["node", os.path.join(TOOLS, "js_literal.mjs"), tmp, marker], capture_output=True, text=True, check=True).stdout
    finally:
        os.remove(tmp)
    return json.loads(out)


def replace_literal(s, marker, fn):
    lit = literal(s, marker)
    val = fn(lit["value"])
    return s[:lit["start"]] + json.dumps(val, ensure_ascii=False).replace("</", "<\\/") + s[lit["end"]:]


def set_inner(s, key, new):
    pat = re.compile(r'(<(\w+)\b[^>]*\bdata-i18n="%s"[^>]*>)(.*?)(</\2>)' % re.escape(key), re.S)
    s2, n = pat.subn(lambda m: m.group(1) + new + m.group(4), s, count=1)
    assert n == 1, "elemento data-i18n=%s non trovato" % key
    return s2


def set_ph(s, key, new):
    s2, n = re.subn(r'(data-ph="%s" placeholder=")[^"]*(")' % re.escape(key), lambda m: m.group(1) + E(new) + m.group(2), s, count=1)
    assert n == 1, key
    return s2


def rep(s, a, b):
    assert s.count(a) == 1, "testo non trovato o ripetuto: " + a[:80]
    return s.replace(a, b)


def lis(items, raw=False):
    return "".join("<li>%s</li>" % (x if raw else E(x)) for x in items)


def extra_keys(key, S, l):
    c, d = COMMON[l], S[l]
    return {
        "x_eye": E(d["eye"]), "x_req_h": E(c["req_h"]), "x_req": lis(d["req"]), "x_dates_h": E(c["dates_h"]), "x_dates": lis(d["dates"]),
        "x_today_h": E(c["today_h"]), "x_today": lis(d["today"], raw=True), "x_note": E(c["note"]),
        "x_next_h": E(c["next_h"]), "x_next": lis(d["next"]),
        "x_faq_h": E(c["faq_h"]), "x_faq": "".join("<dt>%s</dt><dd>%s</dd>" % (E(q), E(a)) for q, a in d["faq"]),
        "pf_h": E(d["form_h"]), "pf_p": E(d["form_p"]), "pf_role": E(c["role"]), "pf_r1": E(d["r1"]), "pf_r2": E(d["r2"]), "pf_r3": E(d["r3"]),
        "pf_other": E(c["r_other"]), "pf_send": E(c["send"]), "pf_consent": c["consent"], "pf_thanks": E(c["thanks"]),
        "pf_company": c["company"], "pf_msg": c["msg"],
    }


SECTION = """  <section id="req">
    <div class="eyebrow" data-i18n="x_eye">{x_eye}</div>
    <h2 class="sh" data-i18n="x_req_h">{x_req_h}</h2>
    <div class="xgrid">
      <div class="xcard"><ul data-i18n="x_req">{x_req}</ul></div>
      <div class="xcard"><h3 data-i18n="x_dates_h">{x_dates_h}</h3><ul data-i18n="x_dates">{x_dates}</ul></div>
    </div>
    <div class="xcard"><h3 data-i18n="x_today_h">{x_today_h}</h3><ul data-i18n="x_today">{x_today}</ul><p class="xn" data-i18n="x_note">{x_note}</p></div>
    <div class="xcard"><h3 data-i18n="x_next_h">{x_next_h}</h3><ul data-i18n="x_next">{x_next}</ul></div>
    <div class="xcard"><h3 data-i18n="x_faq_h">{x_faq_h}</h3><dl class="xfaq" data-i18n="x_faq">{x_faq}</dl></div>
  </section>

  <section id="pilot">
    <div class="xcard">
      <h3 data-i18n="pf_h">{pf_h}</h3>
      <p data-i18n="pf_p">{pf_p}</p>
      <form id="pf" class="pf" autocomplete="on">
        <input type="email" name="email" required placeholder="Email" aria-label="email">
        <input type="text" name="company" required data-ph="pf_company" placeholder="{pf_company}" aria-label="company">
        <select name="kind" aria-label="role"><option value="{key}-1" data-i18n="pf_r1">{pf_r1}</option><option value="{key}-2" data-i18n="pf_r2">{pf_r2}</option><option value="{key}-3" data-i18n="pf_r3">{pf_r3}</option><option value="{key}-other" data-i18n="pf_other">{pf_other}</option></select>
        <textarea name="message" rows="2" data-ph="pf_msg" placeholder="{pf_msg}" aria-label="message"></textarea>
        <div><button class="btn" data-i18n="pf_send">{pf_send}</button> <span class="xn" data-i18n="pf_consent">{pf_consent}</span></div>
      </form>
      <span hidden id="pfThanks" data-i18n="pf_thanks">{pf_thanks}</span>
      <div id="pfMsg"></div>
    </div>
  </section>

"""

CSS = """  .xgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1rem;margin-bottom:1rem}
  .xcard{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.3rem;margin-bottom:1rem}
  .xcard h3{margin:0 0 .5rem;font-size:1.1rem}.xcard ul{margin:0;padding-left:1.2rem;color:var(--ink-soft)}.xcard li{margin:.35rem 0}
  .xn{font-size:.82rem;color:var(--ink-faint)}.xfaq dt{font-weight:600;margin-top:.9rem}.xfaq dd{margin:.25rem 0 0;color:var(--ink-soft)}
  .pf{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.6rem}.pf textarea,.pf div{grid-column:1/-1}
  .pf input,.pf select,.pf textarea{font:inherit;padding:.6rem .7rem;border:1px solid var(--line-strong,#ccc);border-radius:9px;background:var(--surface)}
</style>
</head>"""

SCRIPT = """<script>
(function(){
  var f=document.getElementById('pf'); if(!f) return;
  f.addEventListener('submit',async function(e){ e.preventDefault(); var m=document.getElementById('pfMsg');
    try{ var r=await fetch('%s/leads',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:f.elements.email.value,company:f.elements.company.value,kind:f.elements.kind.value,source:'%s-page',message:f.elements.message.value})});
      if(!r.ok) throw new Error('HTTP '+r.status);
      m.innerHTML='<p class="lead-ok" style="display:block">'+document.getElementById('pfThanks').textContent+'</p>'; f.reset(); }
    catch(err){ m.innerHTML='<p style="color:var(--bad)">'+String(err.message).replace(/[<>&]/g,'')+'</p>'; } });
})();
</script>
</body>"""


def examples_js(key):
    """Appezzamenti reali di esempio (tools/examples/<key>.json, scelti e verificati da tools/pick_examples.py)."""
    f = os.path.join(TOOLS, "examples", key + ".json")
    if not os.path.exists(f):
        return None
    d = json.load(open(f, encoding="utf-8"))
    by = {p["id"]: p for p in d["plots"]}
    hero = [{"id": i, "v": by[i]["verdict"], "r": [[y, x] for x, y in by[i]["geometry"]["coordinates"][0]]} for i in d["hero"]]
    ex = ["{id:%s, c:%s, lat:'%s', lng:'%s', a:'%s', geom:%s}" % (json.dumps(i), json.dumps(d["country"]), by[i]["lat"], by[i]["lng"],
          by[i]["area_ha"], json.dumps(by[i]["geometry"], separators=(",", ":"))) for i in d["example"]]
    return d, json.dumps(hero, separators=(",", ":")), "  var EXAMPLE = [\n    " + ",\n    ".join(ex) + "\n  ];"


base = open(SRC, encoding="utf-8").read()
api = re.search(r'var API_URL = "([^"]+)"', base).group(1)
meta_out = {}
for key, S in (("cocoa", COCOA), ("wood", WOOD)):
    page = key + ".html"
    O = {l: dict(v) for l, v in OVR[key].items()}
    exj0 = examples_js(key)
    if exj0:   # didascalia con il paese e la fonte degli appezzamenti reali
        ctry = exj0[0]["country"]
        for l in LANGS:
            O[l]["hero_src"] = SRC_TPL[key][l].format(country=COUNTRY.get(ctry, {}).get(l, ctry))
    s = base
    s = rep(s, '<html lang="en" data-commodity="coffee">', '<html lang="en" data-commodity="%s">' % key)
    # titolo e descrizione (inglese; le altre lingue da commodity_meta.json)
    title, desc = S["en"]["meta"]
    s = re.sub(r"<title>[^<]*</title>", "<title>%s</title>" % E(title), s, count=1)
    for prop, val in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:image:alt"', title), ('name="twitter:title"', title), ('name="twitter:description"', desc)):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % re.escape(prop), lambda m, v=val: m.group(1) + E(v, quote=True) + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r"\g<1>https://eudrzy.com/%s\g<2>" % page, s, count=1)
    # testi inglesi nella pagina
    for k, v in O["en"].items():
        if k.startswith("qa_"):
            continue
        s = set_ph(s, k, v) if k.startswith("ph_") else set_inner(s, k, v)
    # la scheda «checklist per torrefazioni» diventa «partecipa al pilota»
    s = rep(s, '<a class="go-card" id="clLink" href="eudr-checklist.html" data-href-de="/eudr-checkliste.html">', '<a class="go-card" href="#pilot">')
    # sezione EUDR per la materia prima + modulo pilota, prima della fascia finale
    x_en = extra_keys(key, S, "en")
    s = rep(s, '  <section>\n    <div class="band">', SECTION.format(key=key, **x_en) + '  <section>\n    <div class="band">')
    s = rep(s, "</style>\n</head>", CSS)
    s = rep(s, "</script>\n</body>", "</script>\n" + SCRIPT % (api, key))

    def fix_T(T):
        for l in LANGS:
            if l == "en":
                continue
            T.setdefault(l, {})
            T[l].update({k: v for k, v in O[l].items() if not k.startswith("qa_")})
            T[l].update(extra_keys(key, S, l))
        return T

    def fix_QA(QA):
        for l in LANGS:
            QA[l]["buy_small"][3] = O[l]["qa_buy4"]
            if "qa_ds0" in O[l]:
                QA[l]["direct_small"][0] = O[l]["qa_ds0"]
        return QA

    s = replace_literal(s, "var T = {", fix_T)
    s = replace_literal(s, "var QA={", fix_QA)
    # appezzamenti reali di esempio per questa materia prima (mappa in alto e «Carica esempio»)
    exj = examples_js(key)
    if exj:
        d, hero_js, ex_js = exj
        s, n1 = re.subn(r"  var HERO=\[.*?\];\n", lambda m: "  var HERO=" + hero_js + ";\n", s, count=1, flags=re.S)
        s, n2 = re.subn(r"  var EXAMPLE = \[.*?\n  \];", lambda m: ex_js, s, count=1, flags=re.S)
        assert n1 == 1 and n2 == 1, "HERO/EXAMPLE non trovati"
    # nessun testo «roaster/torrefazione» deve restare nelle parti cambiate
    open(os.path.join(SITE, page), "w", encoding="utf-8").write(s)
    meta_out[page] = {l: S[l]["meta"] for l in LANGS if l != "en"}
    print("ok", page)

json.dump(meta_out, open(os.path.join(TOOLS, "commodity_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
