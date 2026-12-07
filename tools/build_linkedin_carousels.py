"""Caroselli LinkedIn (PDF 1080x1350) con il marchio EUDRzy.
Uso: python3 tools/build_linkedin_carousels.py [cartella_uscita]
Genera linkedin-<lang>-<imp|geo|chk>.pdf per le lingue presenti in SLIDES (per ora: it).
Fatti: Reg. (UE) 2023/1115 mod. 2025/2650; chi compra da importatore UE: dal 30/12/2026 a ogni dimensione.
"""
import sys, os, html as H
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parent.parent
if len(sys.argv) < 2: raise SystemExit("Uso: python3 tools/build_linkedin_carousels.py <cartella_uscita fuori dal sito>")
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

TAG = {"it": "l'EUDR resa facile: caffè, cacao, legno"}
FOOT = {"it": "Screening satellitare, non consulenza legale · Servizio privato, non collegato alla Commissione europea"}

# Ogni slide: (kicker, titolo, testo). La prima è la copertina, l'ultima la chiamata all'azione: (kicker, titolo, URL mostrato, frase).
SLIDES = {
 "it": {
  "imp": [
   ("EUDR · torrefazioni", "Compri caffè verde da un importatore UE?", "3 domande da fare adesso al tuo importatore."),
   ("Cosa vale per te", "Dal 30 dicembre 2026, a ogni dimensione", "Non presenti la dichiarazione di dovuta diligenza: la presenta l'importatore. Se sei il primo acquirente dopo di lui, conservi il suo numero di riferimento per almeno 5 anni."),
   ("Domanda 1", "Il numero di riferimento", "Per ogni consegna, meglio se scritto in fattura o bolla, lotto per lotto."),
   ("Domanda 2", "Gli appezzamenti di origine", "La geolocalizzazione dei terreni dove è cresciuto il caffè: un punto, o il poligono sopra i 4 ettari."),
   ("Domanda 3", "Come è stato verificato?", "Come si è controllato che non c'è stata deforestazione dopo il 31 dicembre 2020?"),
   ("Gratis", "Controlla gli appezzamenti da te", "eudrzy.com/it/coffee.html", "Mappa satellitare e PDF in pochi secondi."),
  ],
  "geo": [
   ("EUDR · TRACES", "Il tuo GeoJSON è stato respinto da TRACES?", "Quasi sempre è uno di questi 5 errori."),
   ("Errore 1", "Coordinate invertite", "Prima la longitudine, poi la latitudine: [-75.681204, 4.531187]."),
   ("Errore 2", "Troppo pochi decimali", "Servono 6 decimali: 4.531187, non 4.53."),
   ("Errore 3", "Oltre 4 ettari come punto", "Sopra i 4 ettari serve il poligono con il confine dell'appezzamento."),
   ("Errore 4", "Poligoni che si intersecano", "Vertici in ordine attorno all'appezzamento, senza forme a otto."),
   ("Errore 5", "Codice paese sbagliato", "Due lettere ISO: CO, non COL e non Colombia."),
   ("Gratis", "Validatore GeoJSON", "eudrzy.com/it/geojson-validator.html", "Trova gli errori e ne corregge molti in automatico. Il file resta nel tuo browser."),
  ],
  "chk": [
   ("EUDR · torrefazioni", "L'EUDR in 5 passi", "Cosa fare prima del 30 dicembre 2026."),
   ("Passo 1", "Chiarisci il tuo ruolo", "Compri da un importatore UE o importi tu? Da qui dipendono date e obblighi."),
   ("Passo 2", "Raccogli i numeri di riferimento", "Uno per ogni consegna dell'importatore, lotto per lotto."),
   ("Passo 3", "Prepara il commercio diretto", "Se importi da te: geolocalizzazione, verifica e dichiarazione in TRACES prima dell'importazione."),
   ("Passo 4", "Guarda gli appezzamenti", "Lo screening satellitare mostra dove la foresta è cambiata dopo il 31 dicembre 2020."),
   ("Passo 5", "Conserva tutto per 5 anni", "Fornitori, clienti, numeri e documenti, pronti per una richiesta dell'autorità."),
   ("2 domande", "Cosa vale per te?", "eudrzy.com/it/coffee.html", "Rispondi a 2 domande e vedi date e obblighi per la tua torrefazione."),
  ],
 }
}

LOGO = (SITE / "assets/favicon.svg").read_text()
FONTS = (SITE / "assets/fonts").as_uri()

CSS = f"""
@font-face{{font-family:'Bricolage Grotesque';font-weight:200 800;src:url({FONTS}/bricolage-grotesque-latin-standard-normal.woff2) format('woff2-variations')}}
@font-face{{font-family:'Bricolage Grotesque';font-weight:200 800;src:url({FONTS}/bricolage-grotesque-latin-ext-standard-normal.woff2) format('woff2-variations');unicode-range:U+0100-02BA,U+1E00-1EFF}}
@font-face{{font-family:'IBM Plex Mono';font-weight:500;src:url({FONTS}/ibm-plex-mono-latin-500-normal.woff2) format('woff2')}}
@page{{size:1080px 1350px;margin:0}}
*{{box-sizing:border-box;margin:0}}
body{{font-family:'Bricolage Grotesque',sans-serif;color:#15211B}}
.s{{width:1080px;height:1350px;padding:90px 96px;display:flex;flex-direction:column;background:#F6F7F4;page-break-after:always;position:relative;overflow:hidden}}
.s.dark{{background:#173226;color:#F1F5F2}}
.top{{display:flex;align-items:center;gap:22px}}
.top svg{{width:84px;height:84px;flex:none}}
.brand{{font-size:46px;font-weight:700;letter-spacing:-.01em}}
.tag{{font-size:26px;color:#4A574F;margin-top:2px}}
.dark .tag{{color:#A9C7B6}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center}}
.k{{font-family:'IBM Plex Mono',monospace;font-size:30px;font-weight:500;text-transform:uppercase;letter-spacing:.12em;color:#1E6A48;margin-bottom:34px}}
.dark .k{{color:#8FD3AE}}
h1{{font-size:98px;line-height:1.02;font-weight:750;letter-spacing:-.02em}}
h2{{font-size:84px;line-height:1.05;font-weight:720;letter-spacing:-.015em}}
p{{font-size:46px;line-height:1.3;color:#4A574F;margin-top:40px;max-width:880px}}
.dark p{{color:#D5E3DA}}
.url{{font-family:'IBM Plex Mono',monospace;font-size:38px;font-weight:500;background:#8FD3AE;color:#173226;padding:22px 30px;border-radius:18px;display:inline-block;margin-top:48px}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:40px;font-size:22px;color:#7D887F}}
.dark .bot{{color:#A9C7B6}}
.n{{font-family:'IBM Plex Mono',monospace;font-size:28px;font-weight:500;white-space:nowrap}}
.bar{{position:absolute;left:0;top:0;height:14px;background:#1E6A48}}
.dark .bar{{background:#8FD3AE}}
"""

def page(lang, slides):
    out = []
    n = len(slides)
    for i, (k, t, x, *sub) in enumerate(slides, 1):
        first, last = i == 1, i == n
        cls = "s dark" if (first or last) else "s"
        if last:
            body = f'<div class="k">{H.escape(k)}</div><h2>{H.escape(t)}</h2>' + (f'<p>{H.escape(sub[0])}</p>' if sub else '') + f'<span class="url">{H.escape(x)}</span>'
        else:
            hx = "h1" if first else "h2"
            body = f'<div class="k">{H.escape(k)}</div><{hx}>{H.escape(t)}</{hx}><p>{H.escape(x)}</p>'
        swipe = "Scorri →" if first else ""
        out.append(f'''<section class="{cls}"><div class="bar" style="width:{i/n*100:.1f}%"></div>
<div class="top">{LOGO}<div><div class="brand">EUDRzy</div><div class="tag">{H.escape(TAG[lang])}</div></div></div>
<div class="mid">{body}</div>
<div class="bot"><span>{H.escape(FOOT[lang])}</span><span class="n">{swipe or f"{i}/{n}"}</span></div></section>''')
    return f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><style>{CSS}</style><body>{"".join(out)}</body></html>'

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for lang, sets in SLIDES.items():
        for key, slides in sets.items():
            src = OUT / f"linkedin-{lang}-{key}.html"
            src.write_text(page(lang, slides))
            pg.goto(src.as_uri()); pg.wait_for_timeout(300)
            pg.evaluate("document.fonts.ready")
            bad = pg.evaluate("[...document.querySelectorAll('.s')].filter(s=>s.scrollHeight>s.clientHeight+1).length")
            if bad: raise SystemExit(f"{src.name}: {bad} slide troppo piene")
            pg.pdf(path=str(OUT / f"linkedin-{lang}-{key}.pdf"), width="1080px", height="1350px", print_background=True)
            pg.screenshot(path=str(OUT / f"linkedin-{lang}-{key}-p1.png"), clip={"x":0,"y":0,"width":1080,"height":1350})
            print(OUT / f"linkedin-{lang}-{key}.pdf")
    b.close()
