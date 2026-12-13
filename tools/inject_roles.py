"""Inserisce nella home (index.html e /xx/index.html) il blocco «in quale caso sei?» con gli obblighi
per categoria e i servizi EUDRzy per ciascuna (testi in roles_texts.py). Idempotente: sostituisce il blocco
se c'è già. Le home sono state ritoccate a mano dopo l'ultima generazione, quindi non si rigenerano."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roles_texts import ROLES, OUT, OLD_KEYS, GUIDE

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
FILES = {"en": "index.html", "de": "de/index.html", "it": "it/index.html", "fr": "fr/index.html",
         "es": "es/index.html", "pl": "pl/index.html"}
LINK = {"#qc": "#qc", "app.html": "/app.html"}

CSS = """
/* categorie EUDR (10/12/2026) */
.roles{margin:0 0 3rem;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:16px;padding:1.6rem}
.roles .rh{font-size:1.45rem;margin:0 0 1.2rem}
.roles .q{margin:0 0 1.3rem}
.roles .q[hidden],.roles .res[hidden]{display:none}
.roles .ql{font-weight:600;margin:0 0 .6rem}
.roles .opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(13rem,1fr));gap:.7rem}
.roles .opt{font:inherit;text-align:left;cursor:pointer;background:var(--surface-2);border:2px solid transparent;border-radius:12px;padding:.85rem 1rem;color:inherit}
.roles .opt b{display:block;font-size:1.08rem;margin-bottom:.2rem}
.roles .opt span{color:var(--ink-soft);font-size:.92rem;line-height:1.4}
.roles .opt:hover{border-color:var(--accent)}
.roles .opt:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.roles .opt[aria-pressed=true]{border-color:var(--accent);background:var(--accent-soft)}
.roles .res{border-left:6px solid var(--accent);background:var(--accent-soft);border-radius:10px;padding:1.1rem 1.3rem}
.roles .res.f{border-left-color:var(--warn);background:var(--warn-soft)}
.roles .tag{display:inline-block;font-size:.85rem;font-weight:600;background:var(--surface);color:var(--ink);border-radius:99px;padding:.15rem .7rem;margin-bottom:.5rem}
.roles .res h4{font-size:1.25rem;margin:0 0 .6rem;line-height:1.3}
.roles .res ul{margin:0 0 .7rem;padding-left:1.1rem;display:grid;gap:.3rem;line-height:1.5}
.roles .res li{list-style:disc;border:0;padding:0;margin:0}
.roles .res li::before{content:none}
.roles .res p{margin:0 0 .9rem}
.roles .again{font:inherit;background:none;border:0;color:var(--ink-soft);text-decoration:underline;cursor:pointer;margin-left:1rem}
.roles .fine{margin:1rem 0 0;font-size:.85rem;color:var(--ink-soft)}
.eu.one{grid-template-columns:1fr}
"""

JS = """<script>(function(){var r=document.getElementById('roles');if(!r)return;var a={};
function show(){r.querySelector('[data-q=b]').hidden=!a.a;r.querySelectorAll('.res').forEach(function(x){x.hidden=x.dataset.k!==(a.a&&a.b?a.a+a.b:'')});
r.querySelectorAll('.opt').forEach(function(o){o.setAttribute('aria-pressed',a[o.dataset.q]===o.dataset.v)});}
r.addEventListener('click',function(e){var o=e.target.closest('.opt');if(o){a[o.dataset.q]=o.dataset.v;show();if(a.a&&a.b){var x=r.querySelector('.res:not([hidden])');x&&x.scrollIntoView({block:'nearest',behavior:'smooth'});}}
if(e.target.closest('.again')){a={};show();}});show();})();</script>"""


def block(l):
    s = ROLES[l]
    def opt(q, v, k):
        return ('<button type="button" class="opt" data-q="%s" data-v="%s" aria-pressed="false"><b data-t="%s">%s</b>'
                '<span data-t="%s_s">%s</span></button>' % (q, v, k, E(s[k]), k, E(s[k + "_s"])))
    q1 = ('<div class="q" data-q="a"><p class="ql" data-t="q1">%s</p><div class="opts">%s%s%s</div></div>'
          % (E(s["q1"]), opt("a", "p", "q1a"), opt("a", "b", "q1b"), opt("a", "i", "q1c")))
    q2 = ('<div class="q" data-q="b"><p class="ql" data-t="q2">%s</p><div class="opts">%s%s</div></div>'
          % (E(s["q2"]), opt("b", "s", "q2a"), opt("b", "l", "q2b")))
    res = ""
    for k, (kind, link) in OUT.items():
        lis = "".join("<li>%s</li>" % E(x) for x in s[k + "_do"])
        tg = "tag_l" if kind == "l" else "tag_f"
        res += ('<div class="res %s" data-k="%s" hidden aria-live="polite"><span class="tag" data-t="%s">%s</span>'
                '<h4 data-t="%s_t">%s</h4><ul data-tl="%s_do">%s</ul>'
                '<p><b data-t="lbl_when">%s</b> <span data-t="%s_when">%s</span></p>'
                '<a class="btn" href="%s" data-t="%s_cta">%s</a><button type="button" class="again" data-t="restart">%s</button></div>'
                % (kind, k, tg, E(s[tg]), k, E(s[k + "_t"]), k, lis, E(s["lbl_when"]), k, E(s[k + "_when"]),
                   LINK[link], k, E(s[k + "_cta"]), E(s["restart"])))
    return ('<!-- roles:start -->\n    <div class="roles" id="roles"><h3 class="rh" data-t="roles_h">%s</h3>%s%s%s'
            '<p class="fine"><a href="%s" data-t="guide_link">%s</a></p><p class="fine" data-t="roles_note">%s</p></div>%s\n    <!-- roles:end -->\n'
            % (E(s["roles_h"]), q1, q2, res, GUIDE[l], E(s["guide_link"]), E(s["roles_note"]), JS))


def main():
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
        t = re.sub(r"\n/\* categorie EUDR \(10/12/2026\) \*/.*?\.eu\.one\{grid-template-columns:1fr\}\n", "", t, flags=re.S)
        t = t.replace("</style>", CSS + "</style>", 1)
        # 3) testi in tutte le lingue dentro GP.strings
        m = re.search(r"GP\.strings = (\{.*?\});\n", t, re.S)
        d = json.loads(m.group(1))
        for ll in d:
            for old in OLD_KEYS:  # chiavi delle versioni precedenti
                d[ll].pop(old, None)
            d[ll].update(ROLES.get(ll, ROLES["en"]))
        t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + t[m.end(1):]
        open(p, "w", encoding="utf-8").write(t)
        print("ok", f, "who removed" if n else "who già tolto")


if __name__ == "__main__":
    main()
