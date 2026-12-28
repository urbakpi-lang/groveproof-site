"""
Test end-to-end di EUDRzy in un browser vero (Chromium/Chrome headless).

Controlla che:
- nessuna pagina lanci errori JavaScript;
- la mappa dell'esempio in homepage disegni i 3 appezzamenti;
- "Carica esempio" mostri 6 risultati, la mappa dei risultati disegni i poligoni,
  e gli esiti calcolati dal motore coincidano con quelli dichiarati (tests/example_expected.json);
- il validatore GeoJSON funzioni sull'esempio e disegni la mappa.

Uso:
  python3 tests/e2e.py --base http://localhost:8765     # copia locale (python3 -m http.server 8765)
  python3 tests/e2e.py --base https://eudrzy.com     # sito online
Opzioni: --chrome /usr/bin/google-chrome (se non si usa il Chromium di Playwright), --no-api (salta la verifica col motore)
Esce con codice 1 se un controllo fallisce.
"""
import argparse, json, os, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = json.load(open(os.path.join(HERE, "example_expected.json")))
LABEL = {"ok": "No forest loss detected", "risk": "At risk", "nofor": "No forest in 2020"}
PAGES = ["/", "/de/", "/it/", "/fr/", "/es/", "/pl/", "/coffee.html", "/de/coffee.html", "/it/coffee.html", "/fr/wood.html", "/es/cocoa.html", "/pl/wood.html", "/geojson-validator.html", "/de/geojson-validator.html",
         "/method.html", "/de/method.html", "/importers.html", "/eudr-kaffee-roesterei.html",
         "/eudr-coffee-roasters.html", "/eudr-checkliste.html", "/eudr-checklist.html",
         "/geojson-traces-anleitung.html", "/geojson-traces-guide.html", "/referenznummer-sorgfaltserklaerung.html", "/dds-reference-number.html", "/geodaten-produzenten-anfordern.html", "/request-geolocation-from-producers.html", "/google-earth-geojson-anleitung.html", "/google-earth-to-geojson-guide.html", "/app.html", "/privacy.html", "/impressum.html", "/legality.html",
         "/legal.html?t=x", "/cocoa.html", "/wood.html", "/it/cocoa.html", "/de/wood.html"]

fails = []


def fail(msg):
    fails.append(msg)
    print("FAIL  " + msg, flush=True)


def ok(msg):
    print("ok    " + msg, flush=True)


def new_page(browser):
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
    ctx.add_init_script("try{localStorage.setItem('gp_notrack','1');localStorage.removeItem('gp_lang')}catch(e){}")
    pg = ctx.new_page()
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    return pg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8765")
    ap.add_argument("--chrome", default=None)
    ap.add_argument("--no-api", action="store_true")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome) if a.chrome else p.chromium.launch()

        # 1) nessun errore JavaScript nelle pagine principali
        for path in PAGES:
            pg = new_page(b)
            r = pg.goto(base + path, wait_until="load", timeout=60000)
            pg.wait_for_timeout(1200)
            if r is None or r.status >= 400:
                fail("%s risponde %s" % (path, r.status if r else "nessuna risposta"))
            elif pg.errors:
                fail("%s: errore JavaScript: %s" % (path, pg.errors[0][:200]))
            else:
                ok("%s senza errori" % path)
            pg.context.close()

        # 1b) home del portale: tre materie prime collegate
        pg = new_page(b)
        pg.goto(base + "/", wait_until="load", timeout=60000)
        hrefs = pg.eval_on_selector_all("#choose a.cm", "e=>e.map(x=>x.getAttribute('href'))")
        if sorted(hrefs) != ["cocoa.html", "coffee.html", "wood.html"]:
            fail("la home non collega caffè, cacao e legno: %s" % hrefs)
        else:
            ok("home: scelta tra caffè, cacao e legno")
        pg.context.close()

        # 1c) pagine cacao e legno: stessa verifica del caffè, mappa d'esempio e modulo pilota
        for path in ("/cocoa.html", "/it/wood.html"):
            pg = new_page(b)
            pg.goto(base + path, wait_until="load", timeout=60000)
            try:
                pg.wait_for_function("document.querySelectorAll('#heroMap path.leaflet-interactive').length>=3", timeout=20000)
                if pg.query_selector("#tool #runBtn") and pg.query_selector("#pilot form#pf"):
                    ok("%s: verifica, mappa d'esempio e modulo pilota presenti" % path)
                else:
                    fail("%s: manca la verifica o il modulo pilota" % path)
            except Exception:
                fail("%s: la mappa dell'esempio non disegna i 3 appezzamenti" % path)
            pg.context.close()

        # 2) pagina caffè: mappa dell'esempio con i 3 appezzamenti
        pg = new_page(b)
        pg.goto(base + "/coffee.html", wait_until="load", timeout=60000)
        try:
            pg.wait_for_function("document.querySelectorAll('#heroMap path.leaflet-interactive').length>=3", timeout=20000)
            ok("mappa dell'esempio: %d poligoni" % pg.eval_on_selector_all("#heroMap path.leaflet-interactive", "e=>e.length"))
        except Exception:
            fail("la mappa dell'esempio in homepage non disegna i 3 appezzamenti")
        chips = pg.eval_on_selector_all("#heroChips .chip2", "e=>e.map(x=>x.innerText)")
        if len(chips) != 3:
            fail("l'esempio in homepage mostra %d esiti invece di 3" % len(chips))
        else:
            bad = 0
            for pid in ("COL-001", "COL-002", "COL-003"):
                txt = next((c for c in chips if pid in c), "")
                if LABEL[EXPECTED[pid]] not in txt:
                    bad += 1
                    fail("esempio in homepage: %s mostra '%s', atteso '%s'" % (pid, txt.replace("\n", " "), LABEL[EXPECTED[pid]]))
            if not bad:
                ok("esiti dell'esempio in homepage coerenti con example_expected.json")

        # 2b) dati propri: senza accettare i termini la verifica non parte
        if pg.query_selector("#accChk"):
            pg.evaluate("localStorage.removeItem('gp_terms'); document.getElementById('accChk').checked=false")
            pg.click("#runBtn")
            pg.wait_for_timeout(400)
            if pg.inner_text("#accNeed").strip():
                ok("verifica con dati propri bloccata finché non si accettano i termini")
            else:
                fail("la verifica con dati propri parte senza accettare i termini")
        else:
            fail("casella di accettazione dei termini mancante")

        # 3) verifica reale col motore su "Load example"
        if not a.no_api:
            pg.click("#loadEx")
            try:
                pg.wait_for_function("""(()=>{const r=document.querySelectorAll('#reslist .resrow');
                    return r.length>=5 && ![...r].some(x=>/Checking|Waking|pending|Not checked|failed/i.test((x.querySelector('.tier')||x).innerText));})()""",
                                     timeout=240000)
            except Exception:
                fail("'Load example': i risultati non sono arrivati entro 4 minuti")
            rows = pg.eval_on_selector_all("#reslist .resrow", "e=>e.map(x=>x.innerText.replace(/\\s+/g,' '))")
            for pid, exp in EXPECTED.items():
                row = next((r for r in rows if pid in r), None)
                if row is None:
                    fail("risultato mancante per %s" % pid)
                elif LABEL[exp] not in row:
                    fail("%s: il motore dice '%s', l'esempio dichiara '%s'" % (pid, row[:160], LABEL[exp]))
            if rows and not any("checked up to" in r or "Satellite alerts" in r for r in rows):
                fail("i risultati non indicano fino a quando sono state controllate le allerte satellitari")
            n = pg.eval_on_selector_all("#map path.leaflet-interactive", "e=>e.length")
            if n < len(EXPECTED):
                fail("la mappa dei risultati disegna %d forme invece di almeno %d" % (n, len(EXPECTED)))
            else:
                ok("verifica dell'esempio: %d risultati, %d forme sulla mappa" % (len(rows), n))
            # PDF subito dai risultati: report salvato con esiti firmati, PDF reale scaricato
            try:
                # la nuova scheda si apre vuota e poi va al PDF (in headless il PDF può diventare un download):
                # si intercetta la richiesta del PDF e lo si scarica a parte
                with pg.context.expect_event("request", predicate=lambda r: "/reports/" in r.url and "/pdf" in r.url,
                                             timeout=120000) as rq:
                    pg.click("#pdfBtn")
                purl = rq.value.url
                resp = pg.request.get(purl, timeout=90000)
                body = resp.body()
                if resp.status == 200 and body[:4] == b"%PDF":
                    ok("PDF dai risultati: %d KB" % (len(body) // 1024))
                else:
                    fail("PDF dai risultati: risposta %s, inizio %r" % (resp.status, body[:20]))
                for extra in pg.context.pages[1:]:
                    extra.close()
            except Exception as e:
                fail("PDF dai risultati non scaricato: %s" % str(e)[:160])
            vis = pg.eval_on_selector_all("#map .leaflet-tooltip.plot-label",
                                          "e=>e.filter(x=>getComputedStyle(x).display!=='none'&&x.getBoundingClientRect().width>0).length")
            if vis < len(EXPECTED):
                fail("sulla mappa dei risultati si vedono %d appezzamenti su %d (zoom troppo lontano?)" % (vis, len(EXPECTED)))
            else:
                ok("mappa dei risultati: tutti i %d appezzamenti visibili con il loro nome" % vis)
        if pg.errors:
            fail("homepage: errore JavaScript durante la verifica: %s" % pg.errors[0][:200])
        pg.context.close()

        # 4) validatore GeoJSON
        pg = new_page(b)
        pg.goto(base + "/geojson-validator.html", wait_until="load", timeout=60000)
        pg.click("#btnEx")
        try:
            pg.wait_for_function("document.querySelectorAll('#list li, #list .it, #list > *').length>0", timeout=20000)
            ok("validatore: elenco dei controlli mostrato")
        except Exception:
            fail("validatore: l'esempio non produce risultati")
        try:
            pg.wait_for_function("document.querySelectorAll('#gmap path.leaflet-interactive').length>0", timeout=20000)
            ok("validatore: mappa disegnata")
        except Exception:
            fail("validatore: la mappa non disegna gli appezzamenti")
        # tabella CSV con intestazioni in spagnolo e portoghese
        csv_res = pg.evaluate("""() => {
          const es = GPV.read("a.csv", "nombre;país;productor;superficie;latitud;longitud\\nLote 3;CO;Finca El Mirador;2.4;4.531187;-75.681204");
          const pt = GPV.read("b.csv", "talhão;país;produtor;área;latitude;longitude\\nTalhão 1;BR;Fazenda Boa Vista;1.5;-21.552000;-45.433000");
          const p = r => r.fc ? [r.fc.features[0].properties, r.fc.features[0].geometry.coordinates] : r.fatal;
          return JSON.stringify([p(es), p(pt)]);
        }""")
        exp = json.dumps([[{"ProductionPlace": "Lote 3", "ProducerName": "Finca El Mirador", "ProducerCountry": "CO", "Area": 2.4}, [-75.681204, 4.531187]],
                          [{"ProductionPlace": "Talhão 1", "ProducerName": "Fazenda Boa Vista", "ProducerCountry": "BR", "Area": 1.5}, [-45.433, -21.552]]], ensure_ascii=False, separators=(",", ":"))
        if csv_res == exp:
            ok("validatore: CSV con intestazioni spagnole e portoghesi convertito")
        else:
            fail("validatore: CSV ES/PT non convertito: %s" % csv_res[:300])
        if pg.errors:
            fail("validatore: errore JavaScript: %s" % pg.errors[0][:200])
        pg.context.close()

        # 5) home: verifica rapida (motore simulato: si controlla l'interfaccia, non i dati satellitari)
        def fake_engine(route):
            req = route.request
            path = req.url.split(".onrender.com")[1].split("?")[0]
            hd = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
            if req.method == "OPTIONS":
                return route.fulfill(status=204, headers=dict(hd, **{"Access-Control-Allow-Methods": "*"}))
            if path == "/quick/quota":
                body = {"logged_in": False, "limit": 5, "used": 0, "left": 5, "max_plots": 25, "window_days": 30}
            elif path in ("/check", "/quick/check"):
                plots = json.loads(req.post_data)["plots"]
                body = {"results": [{"plot_id": x["plot_id"], "verdict": "OK", "confidence": "alta", "sig": "t"} for x in plots]}
            else:
                body = {"ok": True}
            route.fulfill(status=200, content_type="application/json", headers=hd, body=json.dumps(body))
        pg = new_page(b)
        pg.route("**/*.onrender.com/**", fake_engine)
        pg.goto(base + "/it/", wait_until="load", timeout=60000)
        try:
            pg.wait_for_function("document.getElementById('qcQuota1').textContent.indexOf('5')>=0", timeout=15000)
            pg.click("#qcEx")
            pg.wait_for_selector("#qcRes:not(.hide)", timeout=20000)
            rows = pg.locator("#qBody tr").count()
            fixed = pg.inner_text("#qBody tr >> nth=0")
            if rows == 4 and "corrett" in fixed:
                ok("home: verifica rapida dell'esempio (4 appezzamenti, correzioni del file mostrate)")
            else:
                fail("home: verifica rapida, righe %d, prima riga %r" % (rows, fixed[:120]))
        except Exception as e:
            fail("home: la verifica rapida non mostra risultati (%s)" % str(e)[:120])
        if pg.errors:
            fail("home verifica rapida: errore JavaScript: %s" % pg.errors[0][:200])
        pg.context.close()

        # 6) pagina per i produttori: disegno sulla mappa e portoghese
        pg = new_page(b)
        pg.route("**/*.onrender.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                 headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({"org": "Test", "supplier": "", "note": ""})))
        pg.goto(base + "/supply.html?t=test&lang=pt", wait_until="load", timeout=60000)
        pg.wait_for_timeout(800)
        if pg.is_visible("#fWalk") and "GPS" in pg.inner_text("#fWalk") and "Desenhe" in pg.inner_text("#fieldCard"):
            ok("produttori: scheda «disegna o percorri» presente, testi in portoghese")
        else:
            fail("produttori: scheda di disegno o portoghese mancanti")
        if pg.errors:
            fail("produttori: errore JavaScript: %s" % pg.errors[0][:200])
        pg.context.close()
        b.close()

    print("\n%d controllo/i fallito/i" % len(fails) if fails else "\ntutti i controlli superati")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
