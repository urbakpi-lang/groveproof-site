"""Applica a coffee.html i testi rivisti di legal_texts.py (T e QA, in 6 lingue). Idempotente.
Poi: python3 tools/build_home.py && python3 tools/build_commodity.py && node tools/build-lang.mjs <sito>"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from legal_texts import PAGE, QA, L6

P = os.path.join(os.path.dirname(__file__), "..", "coffee.html")
s = open(P, encoding="utf-8").read()
STR = r'"(?:[^"\\]|\\.)*"'

def block(s, start, lang):
    i = s.index("\n    %s: {" % lang, start) + 1
    j = s.index("\n    }", i) if lang != "pl" else s.index("\n  };", i)
    return i, j

t0 = s.index("var T = {")
for l in L6:
    i, j = block(s, t0, l)
    b = s[i:j]
    for k, v in PAGE.items():
        lit = "%s:%s" % (k, json.dumps(v[l], ensure_ascii=False))
        b2, n = re.subn(r'(?<=[\s,{])%s:%s' % (k, STR), lambda m: lit, b, count=1)
        if n == 0:
            b2 = b.replace("%s: {" % l, "%s: {%s, " % (l, lit), 1)
        b = b2
    s = s[:i] + b + s[j:]

# testi inglesi predefiniti nell'HTML
for k, v in PAGE.items():
    s = re.sub(r'(data-i18n="%s"[^>]*>)[^<]*(<)' % k, lambda m: m.group(1) + v["en"] + m.group(2), s)
s = s.replace('<div class="big">5 yrs</div>', '<div class="big" data-i18n="f4n">5 years</div>')
s = s.replace('<div class="big">4%</div>', '<div class="big">≥ 4%</div>')

# risposte del quiz
q0 = s.index("var QA={")
q1 = s.index("\n  };", q0)
qa = s[q0:q1]
SQ = r"'(?:[^'\\]|\\.)*'"
def jsq(x): return "'" + x.replace("\\", "\\\\").replace("'", "\\'") + "'"
for l in L6:
    m = re.search(r"\n\s*%s:\{" % l, qa)
    st = m.end(); en = qa.index("\n", st) if False else None
    for key, rows in QA.items():
        km = re.compile(r"%s:\[((?:%s|\s|,)*)\]" % (key, SQ)).search(qa, st)
        items = re.findall(SQ, km.group(1))
        for idx, txt in rows.items():
            items[idx] = jsq(txt[l])
        new = "%s:[%s]" % (key, ",".join(items))
        qa = qa[:km.start()] + new + qa[km.end():]
s = s[:q0] + qa + s[q1:]
open(P, "w", encoding="utf-8").write(s)
print("ok")
