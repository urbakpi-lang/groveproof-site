"""Inserisce in coffee.html la scelta grande della materia prima, il conto alla rovescia della scadenza
e il riquadro "Cosa cambia il 30 dicembre 2026". Da lanciare una volta sola su coffee.html
(poi: python3 tools/build_commodity.py && node tools/build-lang.mjs <sito>)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from pick_strings import PICK

P = os.path.join(os.path.dirname(__file__), "..", "coffee.html")
s = open(P, encoding="utf-8").read()
if "class=\"pick\"" in s:
    sys.exit("già inserito")
E = PICK["en"]

ICON = {
 "coffee": '<svg viewBox="0 0 48 48" aria-hidden="true"><g transform="rotate(-30 24 24)"><ellipse cx="24" cy="24" rx="13" ry="18" fill="currentColor"/><path d="M24 7C19 15 29 20 24 25C19 30 28 35 24 41" fill="none" stroke="var(--pk-cut)" stroke-width="3" stroke-linecap="round"/></g></svg>',
 "cocoa": '<svg viewBox="0 0 48 48" aria-hidden="true"><g transform="rotate(30 24 24)"><path d="M24 3C36 10 37 36 24 45C11 36 12 10 24 3Z" fill="currentColor"/><path d="M19 11C17 19 17 29 19 37M29 11C31 19 31 29 29 37M24 8V40" fill="none" stroke="var(--pk-cut)" stroke-width="2.4" stroke-linecap="round"/></g></svg>',
 "wood": '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="19" fill="currentColor"/><circle cx="24" cy="24" r="13" fill="none" stroke="var(--pk-cut)" stroke-width="2.4"/><circle cx="24" cy="24" r="7" fill="none" stroke="var(--pk-cut)" stroke-width="2.4"/><path d="M24 24L36 12" stroke="var(--pk-cut)" stroke-width="2.4" stroke-linecap="round"/></svg>',
}
NAMES = {"coffee": "Coffee", "cocoa": "Cocoa", "wood": "Wood"}
cards = "".join(
    f'<a class="pk" href="{k}.html" data-cm="{k}">{ICON[k]}<span><b data-i18n="c_{k}">{NAMES[k]}</b>'
    f'<small data-i18n="pk_{k}">{E["pk_" + k]}</small></span></a>' for k in ("coffee", "cocoa", "wood"))
pick = f'<section class="pick" aria-labelledby="pkQ"><h2 id="pkQ" data-i18n="pk_q">{E["pk_q"]}</h2><nav class="pk-row">{cards}</nav></section>'
s, n = re.subn(r'  <p class="cmd">.*?</p>\n', lambda m: "  " + pick + "\n", s, count=1, flags=re.S)
assert n == 1

dl = (f'<div class="dl" id="dl"><b class="dl-n" id="dlN">28</b><span class="dl-t"><span class="dl-l" data-i18n="dl_lbl">{E["dl_lbl"]}</span>'
      f'<span class="dl-s" data-i18n="dl_sub">{E["dl_sub"]}</span></span></div>')
s, n = re.subn(r'<span class="pill-top" data-i18n="hero_badge">.*?</span>', lambda m: dl, s, count=1)
assert n == 1

steps = "".join(f'<li><h3 data-i18n="ex{i}h">{E["ex%dh" % i]}</h3><p data-i18n="ex{i}p">{E["ex%dp" % i]}</p></li>' for i in (1, 2, 3))
tl = "".join(f'<li class="tl{i}"><b data-i18n="tl{i}d">{E["tl%dd" % i]}</b><span data-i18n="tl{i}">{E["tl%d" % i]}</span></li>' for i in (0, 1, 2))
ex = (f'\n  <section class="exp" id="eudr-2026"><div class="exp-in">'
      f'<div class="exp-head"><h2 data-i18n="ex_h">{E["ex_h"]}</h2><p data-i18n="ex_p">{E["ex_p"]}</p>'
      f'<ol class="exp-tl">{tl}</ol></div>'
      f'<ol class="exp-3">{steps}</ol>'
      f'<p class="exp-risk"><b data-i18n="ex4h">{E["ex4h"]}</b> <span data-i18n="ex4p">{E["ex4p"]}</span>'
      f' <a href="#tool" data-i18n="ex_cta">{E["ex_cta"]}</a></p>'
      f'</div></section>')
i = s.index("  </header>", s.index('class="hero"')) + len("  </header>")
s = s[:i] + ex + s[i:]

# testi tradotti dentro T
def lit(d):
    return ", ".join(f'{k}:{json.dumps(v, ensure_ascii=False)}' for k, v in d.items())
s = s.replace("    en: {", "    en: {" + lit(PICK["en"]) + ", ", 1)
for l in ("de", "it", "fr", "es", "pl"):
    m = re.search(r'\n    %s: \{.*?\n      hero_badge:"[^"]*",' % l, s, flags=re.S)
    assert m, l
    s = s[:m.end()] + "\n      " + lit(PICK[l]) + "," + s[m.end():]

CSS = """
  /* scelta della materia prima */
  .pick{position:relative;z-index:1;margin:1.6rem 0 .4rem}
  .pick h2{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:clamp(1.15rem,2vw,1.45rem);font-weight:700;margin:0 0 .8rem;color:var(--ink);letter-spacing:-.01em}
  .pk-row{display:grid;grid-template-columns:repeat(3,1fr);gap:.8rem}
  .pk{--pk-cut:var(--ground,#F6F7F4);display:flex;align-items:center;gap:.9rem;padding:1rem 1.1rem;border-radius:16px;border:1.5px solid var(--line-strong,#cfd3cc);background:color-mix(in srgb,var(--ground,#fff) 88%,transparent);color:var(--ink);text-decoration:none;transition:border-color .15s,transform .15s}
  .pk svg{flex:none;width:46px;height:46px;color:var(--accent)}
  .pk b{display:block;font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:1.3rem;line-height:1.15}
  .pk small{display:block;font-size:.82rem;color:var(--ink-faint);margin-top:.15rem;line-height:1.35}
  .pk:hover{border-color:var(--accent);transform:translateY(-1px)}
  .pk:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
  .pk.on{--pk-cut:var(--accent);background:var(--accent);border-color:var(--accent);color:#fff}
  .pk.on svg{color:#fff}.pk.on small{color:rgba(255,255,255,.82)}
  @media (max-width:760px){.pk-row{grid-template-columns:1fr}.pk{padding:.75rem .9rem}.pk svg{width:38px;height:38px}}
  /* conto alla rovescia */
  .dl{display:flex;align-items:center;gap:1rem;margin:0 0 1.3rem;padding:.8rem 1.1rem .8rem .9rem;border-radius:16px;background:color-mix(in srgb,var(--accent) 10%,var(--ground,#fff));border-left:5px solid var(--accent);max-width:34rem}
  .dl-n{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:3.2rem;line-height:1;font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums}
  .dl-t{display:flex;flex-direction:column;gap:.2rem}
  .dl-l{font-weight:700;color:var(--ink);font-size:1.02rem}
  .dl-s{font-size:.85rem;color:var(--ink-soft,#4a5650);line-height:1.4}
  .dl.done .dl-n{display:none}
  /* cosa cambia */
  .exp{position:relative;z-index:1;margin:2.2rem 0 1rem;border-radius:22px;background:var(--canopy,#10382A);color:#EEF3EE;overflow:hidden}
  .exp-in{padding:clamp(1.4rem,3.5vw,2.6rem);display:grid;gap:1.6rem}
  .exp h2{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:clamp(1.6rem,3.2vw,2.3rem);line-height:1.1;margin:0 0 .6rem;color:#fff;letter-spacing:-.015em}
  .exp-head>p{max-width:46rem;margin:0;color:#C9D8CE;font-size:1.02rem;line-height:1.55}
  .exp-tl{list-style:none;padding:0;margin:1.3rem 0 0;display:grid;grid-template-columns:repeat(3,1fr);position:relative}
  .exp-tl::before{content:"";position:absolute;left:0;right:0;top:7px;height:2px;background:rgba(255,255,255,.22)}
  .exp-tl li{position:relative;padding:1.4rem .8rem 0 0}
  .exp-tl li::before{content:"";position:absolute;left:0;top:0;width:16px;height:16px;border-radius:50%;background:#2F8D5E;box-shadow:0 0 0 4px var(--canopy,#10382A)}
  .exp-tl li.tl1::before{background:#F0B44C;width:20px;height:20px;top:-2px}
  .exp-tl b{display:block;font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:1.15rem;color:#fff}
  .exp-tl li.tl1 b{color:#F6C76C}
  .exp-tl span{display:block;font-size:.85rem;color:#C9D8CE;margin-top:.15rem}
  .exp-3{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:.9rem;counter-reset:c}
  .exp-3 li{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:1.1rem 1.15rem;counter-increment:c}
  .exp-3 h3{margin:0 0 .4rem;font-family:"Bricolage Grotesque",system-ui,sans-serif;font-size:1.15rem;color:#fff;display:flex;gap:.55rem;align-items:baseline}
  .exp-3 h3::before{content:counter(c);display:inline-grid;place-items:center;flex:none;width:1.6rem;height:1.6rem;border-radius:50%;background:#8FD3AE;color:#10382A;font-size:.9rem}
  .exp-3 p{margin:0;color:#C9D8CE;font-size:.92rem;line-height:1.5}
  .exp-risk{margin:0;padding-top:1.1rem;border-top:1px solid rgba(255,255,255,.14);color:#C9D8CE;font-size:.95rem;line-height:1.5}
  .exp-risk b{color:#F6C76C}
  .exp-risk a{color:#fff;font-weight:700;white-space:nowrap;margin-left:.3rem}
  @media (max-width:760px){.exp-3{grid-template-columns:1fr}.exp-tl{grid-template-columns:1fr;gap:.9rem}.exp-tl::before{left:7px;right:auto;top:0;bottom:0;width:2px;height:auto}.exp-tl li{padding:0 0 0 2rem}}
"""
s = s.replace("</style>\n</head>", CSS + "</style>\n</head>", 1)

JS_OLD = "document.querySelectorAll('.cmd a').forEach(function(a){ a.classList.toggle('on',a.getAttribute('data-cm')===c); }); })();"
JS_NEW = ("document.querySelectorAll('.pk').forEach(function(a){ var on=a.getAttribute('data-cm')===c; a.classList.toggle('on',on); if(on) a.setAttribute('aria-current','page'); }); })();\n"
          "  (function(){ var n=document.getElementById('dlN'), box=document.getElementById('dl'); if(!n) return;\n"
          "    var d=Math.ceil((Date.UTC(2026,11,30)-Date.now())/864e5);\n"
          "    if(d>0){ n.textContent=d; } else { box.classList.add('done'); var l=box.querySelector('.dl-l'); l.setAttribute('data-i18n','dl_done'); l.textContent=(T[lang]&&T[lang].dl_done)||T.en.dl_done; box.querySelector('.dl-s').style.display='none'; } })();")
assert s.count(JS_OLD) == 1
s = s.replace(JS_OLD, JS_NEW)
open(P, "w", encoding="utf-8").write(s)
print("ok")
