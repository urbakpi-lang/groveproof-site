import json, re
SITE="/home/claude/groveproof-site/"
src=open(SITE+"eudr-kaffee-roesterei.html").read()
style=re.search(r'<style>.*?</style>',src,re.S).group(0)
style=style.replace('</style>','.guide pre{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:1rem;overflow:auto;font-size:.82rem;line-height:1.5}\n.guide table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}.guide th,.guide td{text-align:left;border-bottom:1px solid var(--line);padding:.5rem .4rem;vertical-align:top}\n</style>')
EX='''{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "ProducerName": "Finca El Mirador",
        "ProducerCountry": "CO",
        "ProductionPlace": "Lote 3",
        "Area": 2.4
      },
      "geometry": { "type": "Point", "coordinates": [-75.681204, 4.531187] }
    },
    {
      "type": "Feature",
      "properties": {
        "ProducerName": "Finca El Mirador",
        "ProducerCountry": "CO",
        "ProductionPlace": "Lote 7",
        "Area": 6.1
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [[
          [-75.684512, 4.528341], [-75.682291, 4.528531],
          [-75.682445, 4.530745], [-75.684693, 4.530571],
          [-75.684512, 4.528341]
        ]]
      }
    }
  ]
}'''
L={
"de":dict(file="geojson-traces-anleitung.html",alt="geojson-traces-guide.html",lang="de",loc="de_DE",
 title="GeoJSON für TRACES erstellen: Anleitung für Kaffee (EUDR) — EUDRzy",
 desc="Schritt für Schritt zur gültigen GeoJSON-Datei für das EUDR-Informationssystem (TRACES): Punkte oder Polygone, Google Earth, QGIS oder CSV, Pflichtfelder, häufige Fehler und kostenlose Prüfung.",
 ogt="GeoJSON für TRACES erstellen: Anleitung für Kaffee",ogd="Punkte oder Polygone, Pflichtfelder, häufige Fehler – und eine kostenlose Prüfung vor dem Upload.",
 meta='Anleitung · Stand: 22. Dezember 2026 · <a href="geojson-traces-guide.html" hreflang="en">English</a>',
 h1="GeoJSON für TRACES erstellen: Schritt für Schritt",
 lead="Wer Kaffee als Erster in die EU bringt, lädt mit der Sorgfaltserklärung die Geolokalisierung jedes Grundstücks in das EUDR-Informationssystem (TRACES) hoch. Das Format dafür ist GeoJSON. Diese Anleitung zeigt, wie Sie aus den Angaben Ihrer Produzenten eine Datei machen, die TRACES akzeptiert.",
 box=["Grundstücke <b>bis 4 Hektar</b>: ein Punkt genügt. <b>Über 4 Hektar</b>: ein Polygon.",
      "Koordinaten in <b>WGS 84 Dezimalgrad</b>, mit <b>6 Nachkommastellen</b>, zuerst Längengrad, dann Breitengrad.",
      "Eigenschaften: <b>ProducerName</b>, <b>ProducerCountry</b> (ISO2, z. B. CO), <b>ProductionPlace</b>, <b>Area</b> (Zahl in Hektar).",
      "Höchstens <b>25 MB</b> Geodaten pro Sorgfaltserklärung."],
 who_h="Wer braucht diese Datei?",
 who="Die Datei braucht, wer die Sorgfaltserklärung abgibt: in der Regel der Importeur, oder Ihre Rösterei, wenn Sie selbst direkt im Ursprungsland kaufen und importieren. Kaufen Sie bei einem EU-Importeur, geben Sie keine eigene Erklärung ab. Viele Röstereien lassen sich die Datei trotzdem geben, um selbst nachzuvollziehen, woher ihr Kaffee kommt (<a href=\"eudr-kaffee-roesterei.html\">Leitfaden zu den Rollen</a>).",
 steps_h="In 6 Schritten zur Datei",
 steps=[("Daten beim Produzenten anfordern","Für jedes Grundstück: Name oder Nummer, Fläche in Hektar und die Lage. Unter 4 ha reicht ein Punkt, etwa aus dem Handy-GPS in der Mitte des Grundstücks. Über 4 ha braucht es die Grenze: einmal mit GPS um das Grundstück gehen oder die Ecken auf einem Satellitenbild markieren. Vorlage für die Anfrage: <a href="geodaten-produzenten-anfordern.html">E-Mail und Tabelle auf Deutsch, Spanisch und Portugiesisch</a>."),
        ("Ein Werkzeug wählen","Mit <b>Google Earth</b> im Browser (kostenlos) zeichnen Sie Punkt oder Polygon und exportieren sie als KML. So geht es: <a href="google-earth-geojson-anleitung.html">Google Earth zu GeoJSON</a>. In <b>QGIS</b> (kostenlos) legen Sie einen Layer an und exportieren ihn als GeoJSON, mit KBS EPSG:4326 und Koordinatengenauigkeit 6. Für Punkte genügt auch eine <b>Tabelle</b>, gespeichert als CSV mit Spalten für Breiten- und Längengrad."),
        ("Eigenschaften eintragen","ProducerName, ProducerCountry als zweistelliger ISO-Code, ProductionPlace und Area als Zahl in Hektar, ohne Anführungszeichen. Groß- und Kleinschreibung der Namen zählt: „area“ statt „Area“ wird ignoriert."),
        ("Geometrie prüfen","Polygone müssen geschlossen sein (erster Punkt = letzter Punkt), ohne Löcher und ohne sich kreuzende Kanten. LineString wird nicht akzeptiert. Vermeiden Sie GeometryCollection und legen Sie jedes Grundstück als eigenes Feature an."),
        ("Datei prüfen und korrigieren","Laden Sie die Datei in die <a href=\"de/geojson-validator.html\">kostenlose GeoJSON-Prüfung</a>. Sie zeigt blockierende Fehler, korrigiert sichere Fälle automatisch und wandelt KML und CSV in GeoJSON um. Die Datei verlässt Ihren Browser nicht."),
        ("Hochladen oder weitergeben","Als Marktteilnehmer laden Sie die Datei mit der Sorgfaltserklärung in TRACES hoch. Als Produzent oder Exporteur geben Sie sie an den Importeur weiter.")],
 ex_h="So sieht eine gültige Datei aus",
 ex_p="Zwei Grundstücke desselben Produzenten: eines unter 4 ha als Punkt, eines über 4 ha als Polygon. Name und Koordinaten sind ein Beispiel.",
 err_h="Die häufigsten Fehler",
 err_cols=("Fehler","Was TRACES verlangt"),
 errs=[("Breiten- und Längengrad vertauscht","Zuerst Längengrad, dann Breitengrad: [-75.681204, 4.531187]"),
       ("Zu wenige Nachkommastellen","6 Nachkommastellen, z. B. 4.531187 statt 4.53"),
       ("Grundstück über 4 ha als Punkt","Ein Polygon mit der Grenze des Grundstücks"),
       ("Polygon schneidet sich selbst","Ecken der Reihe nach um die Fläche, keine Acht"),
       ("Ländercode als Name oder ISO3","Zweistelliger ISO-Code: CO, nicht COL oder Kolumbien"),
       ("Area als Text","Zahl ohne Anführungszeichen: 6.1, nicht \"6,1 ha\""),
       ("Projizierte Koordinaten (UTM, Meter)","WGS 84 Dezimalgrad, vorher z. B. in QGIS umrechnen")],
 cta_h="Datei kostenlos prüfen",cta_p="Die GeoJSON-Prüfung findet diese Fehler, korrigiert viele automatisch und zeigt die Grundstücke auf der Karte. Ohne Konto.",
 cta_a="Zur GeoJSON-Prüfung",cta_url="de/geojson-validator.html",
 faq_h="Häufige Fragen",
 faq=[("Reicht ein Punkt für ein Grundstück unter 4 Hektar?","Ja. Für Grundstücke bis 4 Hektar genügt ein einzelner Punkt. Fehlt Area, nimmt TRACES 4 Hektar an."),
      ("Kann ich eine Excel-Tabelle hochladen?","Nein, TRACES nimmt GeoJSON. Eine Tabelle mit Punkten können Sie als CSV speichern und in der GeoJSON-Prüfung umwandeln."),
      ("Bedeutet eine gültige Datei, dass der Kaffee EUDR-konform ist?","Nein. Das Format ist nur ein Teil. Entwaldung nach dem 31. Dezember 2020, Legalität und Risikobewertung sind eigene Schritte der Sorgfaltspflicht.")],
 src_h="Quellen",
 srcs=[("Europäische Kommission: EUDR GeoJSON File Description (TRACES)","https://eudr.webcloud.ec.europa.eu/tracesnt/help/eudr-documentation/operator/geojson-description.html"),
       ("Verordnung (EU) 2023/1115, Art. 2 Nr. 28 (Geolokalisierung)","https://eur-lex.europa.eu/eli/reg/2023/1115/oj"),
       ("Verordnung (EU) 2025/2650 (Änderung)","https://eur-lex.europa.eu/eli/reg/2025/2650/oj")],
 note="Stand: 22. Dezember 2026. Keine Rechtsberatung. Fragen oder Korrekturen: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
"en":dict(file="geojson-traces-guide.html",alt="geojson-traces-anleitung.html",lang="en",loc="en_GB",
 title="How to create a GeoJSON file for TRACES: guide for coffee (EUDR) — EUDRzy",
 desc="Step by step to a valid GeoJSON file for the EUDR information system (TRACES): points or polygons, Google Earth, QGIS or CSV, required properties, common errors and a free check.",
 ogt="How to create a GeoJSON file for TRACES: guide for coffee",ogd="Points or polygons, required properties, common errors – and a free check before upload.",
 meta='Guide · Updated 22 December 2026 · <a href="geojson-traces-anleitung.html" hreflang="de">Deutsch</a>',
 h1="How to create a GeoJSON file for TRACES, step by step",
 lead="Whoever first places coffee on the EU market uploads the geolocation of every plot to the EUDR information system (TRACES) with the due diligence statement. The format is GeoJSON. This guide shows how to turn your producers' data into a file TRACES accepts.",
 box=["Plots <b>up to 4 hectares</b>: one point is enough. <b>Above 4 hectares</b>: a polygon.",
      "Coordinates in <b>WGS 84 decimal degrees</b>, with <b>6 decimals</b>, longitude first, then latitude.",
      "Properties: <b>ProducerName</b>, <b>ProducerCountry</b> (ISO2, e.g. CO), <b>ProductionPlace</b>, <b>Area</b> (number in hectares).",
      "At most <b>25 MB</b> of geolocation data per due diligence statement."],
 who_h="Who needs this file?",
 who="The file is needed by whoever files the due diligence statement: usually the importer, or your roastery if you buy directly at origin and import yourself. If you buy from an EU importer you don't file your own statement. Many roasters still ask for the file to trace where their coffee comes from (<a href=\"eudr-coffee-roasters.html\">guide to the roles</a>).",
 steps_h="Six steps to the file",
 steps=[("Ask the producer for the data","For every plot: name or number, area in hectares and the location. Under 4 ha a point is enough, for example from a phone GPS in the middle of the plot. Above 4 ha you need the boundary: walk around the plot with GPS or mark the corners on a satellite image. Template for the request: <a href="request-geolocation-from-producers.html">email and table in English, Spanish and Portuguese</a>."),
        ("Pick a tool","In <b>Google Earth</b> in the browser (free) you draw a point or polygon and export it as KML. How to: <a href="google-earth-to-geojson-guide.html">Google Earth to GeoJSON</a>. In <b>QGIS</b> (free) you create a layer and export it as GeoJSON, with CRS EPSG:4326 and coordinate precision 6. For points a <b>spreadsheet</b> saved as CSV, with latitude and longitude columns, is enough."),
        ("Fill in the properties","ProducerName, ProducerCountry as a two-letter ISO code, ProductionPlace and Area as a number in hectares, without quotes. Names are case-sensitive: “area” instead of “Area” is ignored."),
        ("Check the geometry","Polygons must be closed (first point = last point), without holes and without crossing edges. LineString is not accepted. Avoid GeometryCollection and make each plot its own feature."),
        ("Check and fix the file","Load the file into the <a href=\"geojson-validator.html\">free GeoJSON validator</a>. It shows blocking errors, fixes safe cases automatically and converts KML and CSV to GeoJSON. The file never leaves your browser."),
        ("Upload or pass it on","As an operator, upload the file to TRACES with the due diligence statement. As a producer or exporter, pass it on to the importer.")],
 ex_h="What a valid file looks like",
 ex_p="Two plots from the same producer: one under 4 ha as a point, one above 4 ha as a polygon. Name and coordinates are an example.",
 err_h="The most common errors",
 err_cols=("Error","What TRACES expects"),
 errs=[("Latitude and longitude swapped","Longitude first, then latitude: [-75.681204, 4.531187]"),
       ("Too few decimals","6 decimals, e.g. 4.531187 instead of 4.53"),
       ("Plot above 4 ha as a point","A polygon with the plot boundary"),
       ("Self-intersecting polygon","Corners in order around the plot, no figure eight"),
       ("Country as a name or ISO3","Two-letter ISO code: CO, not COL or Colombia"),
       ("Area as text","A number without quotes: 6.1, not \"6.1 ha\""),
       ("Projected coordinates (UTM, metres)","WGS 84 decimal degrees, convert first, e.g. in QGIS")],
 cta_h="Check your file for free",cta_p="The GeoJSON validator finds these errors, fixes many automatically and shows the plots on a map. No account needed.",
 cta_a="Open the GeoJSON validator",cta_url="geojson-validator.html",
 faq_h="Frequently asked questions",
 faq=[("Is a point enough for a plot under 4 hectares?","Yes. For plots up to 4 hectares a single point is enough. Without Area, TRACES assumes 4 hectares."),
      ("Can I upload an Excel sheet?","No, TRACES takes GeoJSON. Save a sheet of points as CSV and convert it in the GeoJSON validator."),
      ("Does a valid file mean the coffee is EUDR-compliant?","No. The format is only one part. Deforestation after 31 December 2020, legality and the risk assessment are separate steps of due diligence.")],
 src_h="Sources",
 srcs=[("European Commission: EUDR GeoJSON File Description (TRACES)","https://eudr.webcloud.ec.europa.eu/tracesnt/help/eudr-documentation/operator/geojson-description.html"),
       ("Regulation (EU) 2023/1115, Art. 2(28) (geolocation)","https://eur-lex.europa.eu/eli/reg/2023/1115/oj"),
       ("Regulation (EU) 2025/2650 (amendment)","https://eur-lex.europa.eu/eli/reg/2025/2650/oj")],
 note="Updated 22 December 2026. Not legal advice. Questions or corrections: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
}
import html as H
for k,d in L.items():
    faqld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in d["faq"]]}
    art={"@context":"https://schema.org","@type":"Article","headline":d["h1"],"inLanguage":d["lang"],"dateModified":"2026-12-22","author":{"@type":"Organization","name":"EUDRzy-Team","url":"https://eudrzy.com/method.html"},"publisher":{"@type":"Organization","name":"EUDRzy"}}
    de=d["lang"]=="de"; dfile=L["de"]["file"]; efile=L["en"]["file"]
    page=f'''<!DOCTYPE html>
<html lang="{d['lang']}">
<head>
<meta charset="utf-8">
<title>{d['title']}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{H.escape(d['desc'])}">
<link rel="canonical" href="https://eudrzy.com/{d['file']}">
<link rel="alternate" hreflang="de" href="https://eudrzy.com/{dfile}">
<link rel="alternate" hreflang="en" href="https://eudrzy.com/{efile}">
<link rel="alternate" hreflang="x-default" href="https://eudrzy.com/{efile}">
<link rel="icon" href="assets/favicon.svg?v=2" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png?v=2" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">
<meta name="theme-color" content="#2E7D52">
<meta property="og:type" content="article">
<meta property="og:site_name" content="EUDRzy">
<meta property="og:title" content="{H.escape(d['ogt'])}">
<meta property="og:description" content="{H.escape(d['ogd'])}">
<meta property="og:url" content="https://eudrzy.com/{d['file']}">
<meta property="og:image" content="https://eudrzy.com/assets/og-eudrzy.jpg">
<meta property="og:locale" content="{d['loc']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/gp.css?v=20261213">
<script src="assets/gp.js?v=20261209"></script>
{style}
<script type="application/ld+json">
{json.dumps(art,ensure_ascii=False)}
</script>
<script type="application/ld+json">
{json.dumps(faqld,ensure_ascii=False)}
</script>
</head>
<body>
<nav class="top" id="gpnav"></nav>
<main class="wrap guide" style="padding-top:2rem">
<div class="meta">{d['meta']}</div>
<h1>{d['h1']}</h1>
<p>{d['lead']}</p>
<div class="box"><b>{'Kurz gesagt' if de else 'In short'}</b>
<ul>
{''.join(f'<li>{b}</li>' for b in d['box'])}
</ul></div>
<h2>{d['who_h']}</h2>
<p>{d['who']}</p>
<h2>{d['steps_h']}</h2>
<ol class="steps">
{''.join(f'<li><b>{t}.</b> {p}</li>' for t,p in d['steps'])}
</ol>
<h2>{d['ex_h']}</h2>
<p>{d['ex_p']}</p>
<pre class="mono">{H.escape(EX)}</pre>
<h2>{d['err_h']}</h2>
<table><thead><tr><th>{d['err_cols'][0]}</th><th>{d['err_cols'][1]}</th></tr></thead><tbody>
{''.join(f'<tr><td>{H.escape(a)}</td><td>{H.escape(b)}</td></tr>' for a,b in d['errs'])}
</tbody></table>
<div class="cta"><h3 style="margin:0 0 .4rem">{d['cta_h']}</h3><p style="margin:0 0 .8rem">{d['cta_p']}</p><a class="btn" href="{d['cta_url']}?utm_source=guide&amp;utm_medium=web&amp;utm_campaign=geojson_guide">{d['cta_a']}</a></div>
<h2>{d['faq_h']}</h2>
{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in d['faq'])}
<h2>{d['src_h']}</h2>
<ul class="src">
{''.join(f'<li><a href="{u}" rel="noopener">{t}</a></li>' for t,u in d['srcs'])}
</ul>
<p class="note">{d['note']}</p>
</main>
<footer class="ft" id="gpfoot"></footer>
<script>GP.lang="{d['lang']}";GP.nav();</script>
</body>
</html>
'''
    open(SITE+d["file"],"w").write(page)
print("ok")
