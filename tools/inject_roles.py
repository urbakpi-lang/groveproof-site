"""Inserisce nella home (index.html e /xx/index.html) il blocco «in quale caso sei?» con gli obblighi
per categoria e i servizi EUDRzy per ciascuna (testi in roles_texts.py). Idempotente: sostituisce il blocco
se c'è già. Le home sono state ritoccate a mano dopo l'ultima generazione, quindi non si rigenerano."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roles_texts import ROLES, LINKS

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
FILES = {"en": "index.html", "de": "de/index.html", "it": "it/index.html", "fr": "fr/index.html",
         "es": "es/index.html", "pl": "pl/index.html"}
LINK = {"#qc": "#qc", "app.html": "/app.html"}

CSS = """
/* categorie EUDR (10/12/2026) */
.roles{margin:0 0 3rem}
.roles .rh{font-size:1.35rem;margin:0 0 .5rem}
.roles .rp{color:var(--ink-soft);max-width:62rem;line-height:1.55;margin:0 0 1.6rem}
.grps{display:grid;grid-template-columns:1fr 1fr;gap:1.6rem}
.grp{display:grid;gap:1rem;align-content:start}
.grp .gh{border-top:4px solid var(--leaf);padding-top:.7rem}
.grp.g2 .gh{border-top-color:var(--canopy)}
.grp .gh h4{font-size:1.15rem;margin:0}
.grp .gh p{margin:.25rem 0 0;color:var(--ink-soft)}
.role{background:#fff;border:1px solid var(--line, #DDE3DA);border-radius:12px;padding:1.1rem 1.2rem}
.role h4{font-size:1.05rem;margin:0 0 .4rem;line-height:1.35}
.role .rw{margin:0 0 .8rem;color:var(--ink-soft);line-height:1.5}
.role .lb{font-weight:600;margin:0 0 .35rem;font-size:.95rem}
.role ul{margin:0 0 .8rem;padding-left:1.1rem;display:grid;gap:.35rem;line-height:1.5;color:var(--ink-soft)}
.role .rwhen{margin:0 0 .8rem;font-size:.95rem}
.role .reu{background:#F1F5EF;border-radius:8px;padding:.7rem .8rem;font-size:.95rem;line-height:1.5}
.role .reu a{display:inline-block;margin-top:.5rem}
.roles .fine{margin-top:1.2rem}
.eu.one{grid-template-columns:1fr}
@media (max-width:900px){.grps{grid-template-columns:1fr}}
"""


def block(l):
    s = ROLES[l]
    def role(i):
        k = "r%d" % i
        lis = "".join("<li>%s</li>" % E(x) for x in s[k + "_do"])
        return ('<article class="role"><h4 data-t="%s_t">%s</h4><p class="rw"><i data-t="lbl_ex">%s</i>: <span data-t="%s_ex">%s</span></p>'
                '<ul data-tl="%s_do">%s</ul>'
                '<p class="rwhen"><b data-t="lbl_when">%s</b> <span data-t="%s_when">%s</span></p>'
                '<div class="reu"><b data-t="lbl_eu">%s</b> <span data-t="%s_eu">%s</span><br>'
                '<a class="btn sm" href="%s" data-t="%s_cta">%s</a></div></article>'
                % (k, E(s[k + "_t"]), E(s["lbl_ex"]), k, E(s[k + "_ex"]), k, lis, E(s["lbl_when"]), k, E(s[k + "_when"]),
                   E(s["lbl_eu"]), k, E(s[k + "_eu"]), LINK[LINKS[k]], k, E(s[k + "_cta"])))
    def grp(n, ids):
        return ('<div class="grp g%d"><div class="gh"><h4 data-t="g%d_h">%s</h4><p data-t="g%d_p">%s</p></div>%s</div>'
                % (n, n, E(s["g%d_h" % n]), n, E(s["g%d_p" % n]), "".join(role(i) for i in ids)))
    return ('<!-- roles:start -->\n    <div class="roles"><h3 class="rh" data-t="roles_h">%s</h3><p class="rp" data-t="roles_p">%s</p>'
            '<div class="grps">%s%s</div><p class="fine" data-t="roles_note">%s</p></div>\n    <!-- roles:end -->\n'
            % (E(s["roles_h"]), E(s["roles_p"]), grp(1, (1, 2)), grp(2, (3, 4)), E(s["roles_note"])))


for l, f in FILES.items():
    p = os.path.join(SITE, f)
    t = open(p, encoding="utf-8").read()
    # 1) blocco HTML: prima delle tre condizioni; la colonna «chi deve fare cosa» lascia il posto alle categorie
    t = re.sub(r"<!-- roles:start -->.*?<!-- roles:end -->\n    ", "", t, flags=re.S)
    t, n = re.subn(r'\n      <div><h3 data-t="who_h">.*?</ul></div>', "", t, count=1, flags=re.S)
    t = t.replace('<div class="eu">', '<div class="eu one">', 1)
    i = t.index('<div class="eu one">')
    t = t[:i] + block(l) + "    " + t[i:]
    # 2) CSS
    t = re.sub(r"\n/\* categorie EUDR \(10/12/2026\) \*/.*?@media \(max-width:900px\)\{\.grps\{grid-template-columns:1fr\}\}\n", "\n", t, flags=re.S)
    t = t.replace("</style>", CSS + "</style>", 1)
    # 3) testi in tutte le lingue dentro GP.strings
    m = re.search(r"GP\.strings = (\{.*?\});\n", t, re.S)
    d = json.loads(m.group(1))
    for ll in d:
        for old in ("lbl_do", "r1_w", "r2_w", "r3_w", "r4_w"):  # chiavi della versione precedente
            d[ll].pop(old, None)
        d[ll].update(ROLES.get(ll, ROLES["en"]))
    t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + t[m.end(1):]
    open(p, "w", encoding="utf-8").write(t)
    print("ok", f, "who removed" if n else "who già tolto")
