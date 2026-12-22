import json, re, sys, html as H
# Guida (c): Google Earth zu GeoJSON / Google Earth to GeoJSON
# Uso: python3 build_earth.py <cartella del sito (per lo stile)> <cartella di uscita>
SITE=(sys.argv[1] if len(sys.argv)>1 else ".").rstrip("/")+"/"
OUT=(sys.argv[2] if len(sys.argv)>2 else SITE).rstrip("/")+"/"
DATE="2026-12-21"
src=open(SITE+"eudr-kaffee-roesterei.html").read()
style=re.search(r'<style>.*?</style>',src,re.S).group(0)
style=style.replace('</style>','.guide pre{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:1rem;overflow:auto;font-size:.82rem;line-height:1.5}\n.guide table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}.guide th,.guide td{text-align:left;border-bottom:1px solid var(--line);padding:.5rem .4rem;vertical-align:top;overflow-wrap:anywhere;hyphens:auto}\n</style>')

EX='''{
  "type": "Feature",
  "properties": {
    "ProducerName": "Finca El Mirador",
    "ProducerCountry": "CO",
    "ProductionPlace": "Lote 7"
  },
  "geometry": {
    "type": "Polygon",
    "coordinates": [[
      [-75.684512, 4.528341], [-75.682291, 4.528531],
      [-75.682445, 4.530745], [-75.684693, 4.530571],
      [-75.684512, 4.528341]
    ]]
  }
}'''

GEO="https://eudr.webcloud.ec.europa.eu/tracesnt/help/eudr-documentation/operator/geojson-description.html"
U=[ "https://eur-lex.europa.eu/eli/reg/2023/1115/oj", GEO,
 "https://support.google.com/mapcontentpartners/answer/15179231?hl=en",
 "https://developers.google.com/maps/documentation/earth/measure-distances",
 "https://developers.google.com/maps/documentation/earth/migrate-from-desktop",
 "https://www.techradar.com/computing/the-impact-to-thousands-of-companies-across-industries-will-be-huge-google-earth-pro-for-desktop-is-being-discontinued-and-some-users-are-furious"]
SDE=["Verordnung (EU) 2023/1115 (EUDR), Art. 2 Nr. 28 (Geolokalisierung)","Europäische Kommission: EUDR GeoJSON File Description (TRACES)","Google: Create a Google Earth KML file (Zeichnen und Exportieren)","Google: Measure distances and areas (Fläche messen)","Google: Migrate from the desktop app to Google Earth web","TechRadar: Ende der Downloads von Google Earth Pro"]
SEN=["Regulation (EU) 2023/1115 (EUDR), Art. 2(28) (geolocation)","European Commission: EUDR GeoJSON File Description (TRACES)","Google: Create a Google Earth KML file (drawing and exporting)","Google: Measure distances and areas","Google: Migrate from the desktop app to Google Earth web","TechRadar: end of Google Earth Pro downloads"]

L={
"de":dict(file="google-earth-geojson-anleitung.html",lang="de",loc="de_DE",camp="google_earth_geojson",
 title="Google Earth zu GeoJSON: Polygone zeichnen und exportieren (EUDR) — EUDRzy",
 desc="So zeichnen Sie Kaffeegrundstücke in Google Earth, exportieren sie als KML und wandeln sie in GeoJSON für TRACES um. Mit häufigen Fehlern und Lösungen (Stand Dezember 2026).",
 ogt="Google Earth zu GeoJSON: Polygone zeichnen und exportieren",ogd="Grundstück zeichnen, als KML exportieren, in GeoJSON für TRACES umwandeln.",
 meta='Anleitung · Stand: 21. Dezember 2026 · <a href="google-earth-to-geojson-guide.html" hreflang="en">English</a>',
 h1="Google Earth zu GeoJSON: Polygone zeichnen und exportieren",
 lead="Für Kaffeegrundstücke über 4 Hektar verlangt die EUDR die Grenze als Polygon. In Google Earth zeichnen Sie sie kostenlos auf dem Satellitenbild. Google Earth exportiert KML, das EU-System TRACES nimmt GeoJSON. Diese Anleitung zeigt beide Schritte: zeichnen und umwandeln.",
 box=["In Google Earth im Browser: <b>„Add path or polygon“</b>, Ecken anklicken, Form schließen, speichern.",
      "Export als <b>KML</b>, nicht als KMZ.",
      "KML in der <a href=\"de/geojson-validator.html\">GeoJSON-Prüfung</a> in <b>GeoJSON</b> umwandeln.",
      "Ein Polygon <b>je Grundstück</b>, ohne Löcher und ohne sich kreuzende Linien."],
 pre_h="Vorher: Punkt oder Polygon?",
 pre=["Bis 4 Hektar genügt ein Punkt mit Breiten- und Längengrad. Über 4 Hektar braucht es ein Polygon mit genug Punkten, um den Umriss zu beschreiben. Ein Polygon ist auch für kleinere Grundstücke erlaubt.",
      "Zeichnen sollte, wer das Grundstück kennt: der Produzent, die Kooperative oder jemand vor Ort. Sie haben noch keine Daten? Dann hilft zuerst die <a href=\"geojson-traces-anleitung.html\">GeoJSON-Anleitung</a>."],
 steps_h="In 8 Schritten vom Satellitenbild zur Datei",
 steps=[("Google Earth öffnen","Gehen Sie im Browser auf earth.google.com. Suchen Sie den Ort oder geben Sie die Koordinaten ein, z. B. 4.5295, -75.6836. Wir nennen die Menüs auf Englisch, die deutschen Namen können abweichen."),
  ("Datei anlegen","Wählen Sie „File“ &gt; „New local KML file“. Die Datei bleibt dann auf Ihrem Computer. Speichern Sie sie selbst, bevor Sie das Fenster schließen."),
  ("Auf 2D stellen","Schauen Sie senkrecht von oben. In der schrägen 3D-Ansicht sitzen die Punkte an Hängen leicht falsch."),
  ("Grenze zeichnen","Klicken Sie auf „Add path or polygon“ und dann der Reihe nach auf die Ecken. Klicken Sie am Ende auf den ersten Punkt und wählen Sie „Close shape“, dann „Done“. Ohne diesen Schritt entsteht eine Linie, und TRACES lehnt Linien ab."),
  ("Benennen und speichern","Klicken Sie auf „Save to project“ und geben Sie den Namen des Grundstücks ein, z. B. „Lote 7“. Bei der Umwandlung wird er zu ProductionPlace."),
  ("Fläche messen","Das Werkzeug „Measure“ zeigt Fläche und Umfang. Die Einheit ändern Sie im Auswahlfeld daneben. 1 Hektar sind 10.000 m². Vergleichen Sie den Wert mit der Angabe des Produzenten."),
  ("Als KML exportieren","Wählen Sie „File“ &gt; „Export as KML file“. Mehrere Grundstücke dürfen in einer Datei stehen."),
  ("In GeoJSON umwandeln","Laden Sie die KML-Datei in die <a href=\"de/geojson-validator.html\">GeoJSON-Prüfung</a>. Sie wandelt sie um, rundet auf 6 Nachkommastellen, zeigt Fehler und die Grundstücke auf der Karte. Laden Sie dann das korrigierte GeoJSON herunter.")],
 pro_h="Und Google Earth Pro auf dem Computer?",
 pro=["Das geht weiterhin: Polygon zeichnen, links unter „Places“ mit der rechten Maustaste anklicken, „Save Place As“ wählen und als Dateityp KML einstellen. Voreingestellt ist oft KMZ, eine gepackte Datei, die unsere Prüfung nicht liest.",
      "Google bietet die Desktop-Version laut Medienberichten ab dem 25. Juni 2027 nicht mehr zum Herunterladen an. Bereits installierte Versionen sollen weiter laufen. Wer neu anfängt, nimmt besser die Browser-Version."],
 ex_h="Was nach der Umwandlung noch fehlt",
 ex_p="KML aus Google Earth enthält die Form und den Namen, aber nicht Produzent und Land. Ergänzen Sie ProducerName und ProducerCountry (zweistelliger ISO-Code) in einem Texteditor oder in QGIS. Area gilt in TRACES nur für Punkte; bei Polygonen ist die Fläche durch die Form gegeben. So sieht ein fertiges Grundstück aus; Name und Koordinaten sind ein Beispiel:",
 err_h="Häufige Fehler beim Zeichnen",err_cols=("Fehler","Lösung"),
 errs=[("Linie statt Polygon","Auf den ersten Punkt klicken und „Close shape“ wählen"),
  ("Linien kreuzen sich","Ecken der Reihe nach um das Grundstück setzen, keine Acht"),
  ("Loch in der Fläche, z. B. um ein Haus oder Waldstück","TRACES nimmt keine Löcher: Fläche in zwei Polygone ohne Loch teilen"),
  ("Ein Polygon um die ganze Farm mit Wald und Weide","Nur das Grundstück mit Kaffee einzeichnen, jedes Grundstück einzeln"),
  ("Schattenkaffee sieht aus wie Wald","Grenze mit dem Produzenten oder per GPS klären, nicht nach dem Bild raten"),
  ("Satellitenbild ist verschoben oder alt","Einige Ecken mit GPS vor Ort vergleichen"),
  ("Datei endet auf .kmz","Neu als KML speichern")],
 cta_h="KML kostenlos umwandeln",cta_p="Die GeoJSON-Prüfung macht aus KML GeoJSON für TRACES und zeigt Fehler im Polygon. Sie läuft in Ihrem Browser, ohne Konto.",
 cta_a="Zur GeoJSON-Prüfung",cta_url="de/geojson-validator.html",
 faq_h="Häufige Fragen",
 faq=[("Kann Google Earth direkt GeoJSON exportieren?","Die Google-Hilfe beschreibt den Export als KML. Die Umwandlung in GeoJSON ist ein eigener Schritt, etwa mit der GeoJSON-Prüfung oder mit QGIS."),
  ("Wie genau muss das Polygon sein?","Die EUDR verlangt Koordinaten mit mindestens sechs Nachkommastellen und genug Punkte für den Umriss des Grundstücks. Sechs Nachkommastellen machen eine ungenaue Zeichnung aber nicht genauer. Im Zweifel mit GPS nachmessen."),
  ("Kann ich auf dem Handy zeichnen?","Messen geht in der App. Für saubere Grenzen und den KML-Export ist ein Computer bequemer."),
  ("Darf ich mehrere Grundstücke in eine Datei packen?","Ja. Jedes Grundstück bekommt ein eigenes Polygon und einen eigenen Namen. Pro Sorgfaltserklärung sind höchstens 25 MB Geodaten möglich."),
  ("Muss ich als Rösterei, die beim EU-Importeur kauft, Polygone zeichnen?","Nein. Die Geodaten gehören zur Sorgfaltserklärung des Importeurs. Als erster Käufer danach bewahren Sie seine Referenznummer mindestens fünf Jahre auf."),
  ("Sehe ich in Google Earth, ob der Kaffee entwaldungsfrei ist?","Nein. Ältere Bilder geben einen ersten Eindruck, ersetzen aber keine Prüfung. Stichtag ist der 31. Dezember 2020. Legalität und Risikobewertung sind eigene Schritte.")],
 src_h="Quellen",srcs=list(zip(SDE,U)),
 note="Stand: 21. Dezember 2026. Keine Rechtsberatung. EUDRzy ist nicht mit Google verbunden. Fragen oder Korrekturen: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
"en":dict(file="google-earth-to-geojson-guide.html",lang="en",loc="en_GB",camp="google_earth_geojson",
 title="Google Earth to GeoJSON: draw and export polygons (EUDR) — EUDRzy",
 desc="How to draw coffee plots in Google Earth, export them as KML and convert them to GeoJSON for TRACES. With common errors and fixes (updated December 2026).",
 ogt="Google Earth to GeoJSON: draw and export polygons",ogd="Draw the plot, export it as KML, convert it to GeoJSON for TRACES.",
 meta='Guide · Updated 21 December 2026 · <a href="google-earth-geojson-anleitung.html" hreflang="de">Deutsch</a>',
 h1="Google Earth to GeoJSON: draw and export polygons",
 lead="For coffee plots above 4 hectares, the EUDR asks for the boundary as a polygon. In Google Earth you can draw it on the satellite image for free. Google Earth exports KML, while the EU system TRACES takes GeoJSON. This guide covers both steps: drawing and converting.",
 box=["In Google Earth in the browser: <b>“Add path or polygon”</b>, click the corners, close the shape, save.",
      "Export as <b>KML</b>, not KMZ.",
      "Convert the KML to <b>GeoJSON</b> in the <a href=\"geojson-validator.html\">GeoJSON validator</a>.",
      "One polygon <b>per plot</b>, with no holes and no crossing lines."],
 pre_h="First: point or polygon?",
 pre=["Up to 4 hectares, one point with latitude and longitude is enough. Above 4 hectares you need a polygon with enough points to describe the outline. A polygon is also allowed for smaller plots.",
      "The person drawing should know the plot: the producer, the cooperative or someone on site. No data yet? Start with the <a href=\"geojson-traces-guide.html\">GeoJSON guide</a>."],
 steps_h="Eight steps from satellite image to file",
 steps=[("Open Google Earth","Go to earth.google.com in your browser. Search for the place or enter the coordinates, e.g. 4.5295, -75.6836."),
  ("Create a file","Choose “File” &gt; “New local KML file”. The file then stays on your computer. Save it yourself before you close the window."),
  ("Switch to 2D","Look straight down. In the tilted 3D view, points on slopes can end up slightly off."),
  ("Draw the boundary","Click “Add path or polygon”, then click the corners in order. At the end, click the first point and choose “Close shape”, then “Done”. Without this step you get a line, and TRACES rejects lines."),
  ("Name and save","Click “Save to project” and enter the name of the plot, e.g. “Lote 7”. It becomes ProductionPlace when you convert the file."),
  ("Measure the area","The “Measure” tool shows area and perimeter. Change the unit in the drop-down next to it. 1 hectare is 10,000 m². Compare the value with what the producer told you."),
  ("Export as KML","Choose “File” &gt; “Export as KML file”. One file can hold several plots."),
  ("Convert to GeoJSON","Load the KML file into the <a href=\"geojson-validator.html\">GeoJSON validator</a>. It converts the file, rounds coordinates to 6 decimals, shows errors and puts the plots on a map. Then download the corrected GeoJSON.")],
 pro_h="What about Google Earth Pro on the desktop?",
 pro=["It still works: draw the polygon, right-click it under “Places” on the left, choose “Save Place As” and set the file type to KML. The default is often KMZ, a compressed file our validator does not read.",
      "According to press reports, Google will stop offering new downloads of the desktop version on 25 June 2027. Existing installations are expected to keep working. If you are starting now, the browser version is the better choice."],
 ex_h="What is still missing after the conversion",
 ex_p="KML from Google Earth holds the shape and the name, but not the producer or the country. Add ProducerName and ProducerCountry (two-letter ISO code) in a text editor or in QGIS. In TRACES, Area applies to points only; for polygons the shape gives the area. A finished plot looks like this; name and coordinates are an example:",
 err_h="Common drawing errors",err_cols=("Error","Fix"),
 errs=[("Line instead of polygon","Click the first point and choose “Close shape”"),
  ("Lines cross each other","Place the corners in order around the plot, no figure eight"),
  ("Hole in the area, e.g. around a house or a patch of forest","TRACES takes no holes: split the area into two polygons without a hole"),
  ("One polygon around the whole farm, with forest and pasture","Draw only the plot with coffee, each plot on its own"),
  ("Shade-grown coffee looks like forest","Settle the boundary with the producer or by GPS, don't guess from the image"),
  ("Satellite image is shifted or old","Compare a few corners with GPS on site"),
  ("File ends in .kmz","Save it again as KML")],
 cta_h="Convert your KML for free",cta_p="The GeoJSON validator turns KML into GeoJSON for TRACES and shows errors in the polygon. It runs in your browser, no account needed.",
 cta_a="Open the GeoJSON validator",cta_url="geojson-validator.html",
 faq_h="Frequently asked questions",
 faq=[("Can Google Earth export GeoJSON directly?","Google's help pages describe export as KML. Converting to GeoJSON is a separate step, for example with the GeoJSON validator or QGIS."),
  ("How accurate does the polygon have to be?","The EUDR asks for coordinates with at least six decimals and enough points to describe the outline of the plot. Six decimals do not make a rough drawing more accurate, though. If in doubt, measure with GPS."),
  ("Can I draw on my phone?","You can measure in the app. For clean boundaries and the KML export, a computer is easier."),
  ("Can I put several plots in one file?","Yes. Each plot gets its own polygon and its own name. The limit is 25 MB of geolocation data per due diligence statement."),
  ("As a roaster buying from an EU importer, do I have to draw polygons?","No. The geolocation is part of the importer's due diligence statement. As the first buyer after them, you keep their reference number for at least five years."),
  ("Can I see in Google Earth whether coffee is deforestation-free?","No. Older images give a first impression but do not replace a check. The cut-off date is 31 December 2020. Legality and the risk assessment are separate steps.")],
 src_h="Sources",srcs=list(zip(SEN,U)),
 note="Updated 21 December 2026. Not legal advice. EUDRzy is not affiliated with Google. Questions or corrections: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
}
dfile=L["de"]["file"]; efile=L["en"]["file"]
for d in L.values():
    de=d["lang"]=="de"
    faqld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in d["faq"]]}
    art={"@context":"https://schema.org","@type":"Article","headline":d["h1"],"inLanguage":d["lang"],"dateModified":DATE,"author":{"@type":"Organization","name":"EUDRzy-Team","url":"https://eudrzy.com/method.html"},"publisher":{"@type":"Organization","name":"EUDRzy"}}
    P=lambda xs:''.join(f'<p>{x}</p>\n' for x in xs)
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
<script src="assets/gp.js?v=20261212"></script>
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
<h2>{d['pre_h']}</h2>
{P(d['pre'])}<h2>{d['steps_h']}</h2>
<ol class="steps">
{''.join(f'<li><b>{t}.</b> {p}</li>' for t,p in d['steps'])}
</ol>
<h2>{d['pro_h']}</h2>
{P(d['pro'])}<h2>{d['ex_h']}</h2>
<p>{d['ex_p']}</p>
<pre class="mono">{H.escape(EX)}</pre>
<h2>{d['err_h']}</h2>
<table><thead><tr><th>{d['err_cols'][0]}</th><th>{d['err_cols'][1]}</th></tr></thead><tbody>
{''.join(f'<tr><td>{H.escape(a)}</td><td>{H.escape(b)}</td></tr>' for a,b in d['errs'])}
</tbody></table>
<div class="cta"><h3 style="margin:0 0 .4rem">{d['cta_h']}</h3><p style="margin:0 0 .8rem">{d['cta_p']}</p><a class="btn" href="{d['cta_url']}?utm_source=guide&amp;utm_medium=web&amp;utm_campaign={d['camp']}">{d['cta_a']}</a></div>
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
    open(OUT+d["file"],"w").write(page)
    print(OUT+d["file"])
