import json, re, sys, html as H
# Guida (b): Geodaten vom Produzenten anfordern / How to request geolocation data from producers
# Uso: python3 tools/build_guide_geodaten.py [cartella del sito] [cartella di uscita]
SITE=(sys.argv[1] if len(sys.argv)>1 else ".").rstrip("/")+"/"
OUT=(sys.argv[2] if len(sys.argv)>2 else SITE).rstrip("/")+"/"
src=open(SITE+"eudr-kaffee-roesterei.html").read()
style=re.search(r'<style>.*?</style>',src,re.S).group(0)
style=style.replace('</style>','.guide pre{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:1rem;overflow:auto;font-size:.82rem;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere}\n.guide pre.csv{white-space:pre;overflow-wrap:normal}\n.guide table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}.guide th,.guide td{text-align:left;border-bottom:1px solid var(--line);padding:.5rem .4rem;vertical-align:top;overflow-wrap:anywhere;hyphens:auto}\n.guide h3.tpl{font-size:1rem;margin:1.4rem 0 .4rem}\n</style>')

ES="""Asunto: Geolocalización de sus parcelas para el lote [n.º] (Reglamento europeo sobre deforestación)

Estimado/a [nombre]:

A partir del 30 de diciembre de 2026, el café que se importa a la Unión Europea necesita la ubicación de cada parcela donde se produjo (Reglamento (UE) 2023/1115). Para el lote [n.º] / contrato [n.º], le pedimos estos datos por parcela:

1. Nombre del productor o de la finca y país
2. Nombre o número de la parcela
3. Superficie en hectáreas
4. Ubicación: hasta 4 ha, un punto (latitud y longitud con 6 decimales); más de 4 ha, el contorno como polígono, por ejemplo un archivo KML de Google Earth
5. Período de cosecha

Puede usar la tabla adjunta. Usaremos estos datos solo para la declaración de diligencia debida en el sistema de información de la UE y solo los compartiremos con [importador / autoridad competente].

¿Hasta qué fecha podría enviárnoslos? Con gusto le ayudamos si tiene preguntas.

Saludos cordiales,
[nombre], [empresa]"""

PT="""Assunto: Geolocalização das suas parcelas para o lote [n.º] (Regulamento europeu sobre desmatamento)

Prezado(a) [nome],

A partir de 30 de dezembro de 2026, o café importado para a União Europeia precisa da localização de cada parcela (talhão) onde foi produzido (Regulamento (UE) 2023/1115). Para o lote [n.º] / contrato [n.º], pedimos estes dados por talhão:

1. Nome do produtor ou da fazenda e país
2. Nome ou número do talhão
3. Área em hectares
4. Localização: até 4 ha, um ponto (latitude e longitude com 6 casas decimais); acima de 4 ha, o contorno como polígono, por exemplo um arquivo KML do Google Earth
5. Período da colheita

Pode usar a planilha em anexo. Usaremos estes dados apenas para a declaração de diligência devida no sistema de informação da UE e só os compartilharemos com [importador / autoridade competente].

Até que data seria possível enviá-los? Estamos à disposição para qualquer dúvida.

Atenciosamente,
[nome], [empresa]"""

DE_MAIL="""Betreff: Geodaten Ihrer Grundstücke für Los [Nr.] (EU-Entwaldungsverordnung)

Guten Tag [Name],

ab dem 30. Dezember 2026 braucht Kaffee, der in die EU eingeführt wird, die Lage jedes Grundstücks, auf dem er gewachsen ist (Verordnung (EU) 2023/1115). Für Los [Nr.] / Kontrakt [Nr.] bitten wir Sie um diese Angaben je Grundstück:

1. Name des Produzenten oder der Farm, Land
2. Name oder Nummer des Grundstücks
3. Fläche in Hektar
4. Lage: bis 4 ha ein Punkt (Breiten- und Längengrad mit 6 Nachkommastellen); über 4 ha die Grenze als Polygon, z. B. als KML-Datei aus Google Earth
5. Erntezeitraum

Sie können die angehängte Tabelle verwenden. Wir nutzen die Angaben nur für die Sorgfaltserklärung im EU-Informationssystem und geben sie nur an [Importeur / zuständige Behörde] weiter.

Bis wann ist das für Sie möglich? Bei Fragen helfen wir gern.

Viele Grüße
[Name], [Firma]"""

EN_MAIL="""Subject: Geolocation of your plots for lot [no.] (EU Deforestation Regulation)

Dear [name],

From 30 December 2026, coffee imported into the EU needs the location of every plot of land where it was grown (Regulation (EU) 2023/1115). For lot [no.] / contract [no.], please send us these details for each plot:

1. Name of the producer or farm, and country
2. Name or number of the plot
3. Area in hectares
4. Location: up to 4 ha, one point (latitude and longitude with 6 decimals); above 4 ha, the boundary as a polygon, for example a KML file from Google Earth
5. Harvest period

You can use the attached table. We will use this data only for the due diligence statement in the EU information system and share it only with [importer / competent authority].

By when could you send it? We are happy to help with any questions.

Kind regards,
[name], [company]"""

CSV="""ProductionPlace;ProducerName;ProducerCountry;Area;latitude;longitude;HarvestPeriod;Lot
Lote 3;Finca El Mirador;CO;2.4;4.531187;-75.681204;2026-10/2027-01;CO-2231
Lote 5;Finca El Mirador;CO;1.8;4.527904;-75.679330;2026-10/2027-01;CO-2231"""

GEO_DE="https://eudr.webcloud.ec.europa.eu/tracesnt/help/eudr-documentation/operator/geojson-description.html"
SRCS_DE=[("Verordnung (EU) 2023/1115 (EUDR), Art. 2 Nr. 28 (Geolokalisierung) und Art. 9 Abs. 1 Buchst. d","https://eur-lex.europa.eu/eli/reg/2023/1115/oj"),
 ("Verordnung (EU) 2025/2650 (Änderung)","https://eur-lex.europa.eu/eli/reg/2025/2650/oj"),
 ("Europäische Kommission: EUDR GeoJSON File Description (TRACES)",GEO_DE),
 ("ITC / Europäische Kommission: Verzeichnis der Zertifizierungssysteme, FAQ","https://lcr.intracen.org/faq")]
SRCS_EN=[("Regulation (EU) 2023/1115 (EUDR), Art. 2(28) (geolocation) and Art. 9(1)(d)","https://eur-lex.europa.eu/eli/reg/2023/1115/oj"),
 ("Regulation (EU) 2025/2650 (amendment)","https://eur-lex.europa.eu/eli/reg/2025/2650/oj"),
 ("European Commission: EUDR GeoJSON File Description (TRACES)",GEO_DE),
 ("ITC / European Commission: certification schemes repository, FAQ","https://lcr.intracen.org/faq")]

L={
"de":dict(file="geodaten-produzenten-anfordern.html",lang="de",loc="de_DE",camp="geodaten_anfordern",
 title="Geodaten vom Produzenten anfordern: Vorlage für E-Mail und Tabelle (EUDR) — EUDRzy",
 desc="Welche Geodaten Sie für die EUDR beim Produzenten anfragen: E-Mail-Vorlagen auf Deutsch, Spanisch und Portugiesisch und eine Tabelle, die sich in GeoJSON für TRACES umwandeln lässt (Stand Dezember 2026).",
 ogt="Geodaten vom Produzenten anfordern: Vorlage für E-Mail und Tabelle",ogd="Was Sie je Grundstück anfragen – mit E-Mail auf Deutsch, Spanisch und Portugiesisch.",
 meta='Anleitung · Stand: 14. Dezember 2026 · <a href="request-geolocation-from-producers.html" hreflang="en">English</a>',
 h1="Geodaten vom Produzenten anfordern: Vorlage für E-Mail und Tabelle",
 lead="Wer Kaffee als Erster in die EU bringt, braucht für die Sorgfaltserklärung die Lage jedes Grundstücks, auf dem er gewachsen ist. Diese Daten hat nur der Produzent, die Kooperative oder der Exporteur. Hier steht, was Sie anfragen, dazu eine E-Mail auf Deutsch, Spanisch und Portugiesisch und eine Tabelle zum Ausfüllen.",
 box=["Je Grundstück: <b>Name oder Nummer, Fläche in Hektar, Lage, Erntezeitraum</b>, dazu Produzent und Land.",
      "Bis 4 Hektar genügt ein <b>Punkt</b>. Darüber braucht es ein <b>Polygon</b>, also die Grenze.",
      "Koordinaten in <b>WGS 84</b> (Dezimalgrad), mit <b>mindestens 6 Nachkommastellen</b>.",
      "Früh fragen: mit dem Kontrakt, nicht erst bei der Lieferung."],
 who_h="Wer fragt wen?",
 who_cols=("Ihre Situation","Wen Sie fragen","Was Sie brauchen"),
 who_rows=[("Sie importieren selbst (Direkthandel)","Farm, Kooperative oder Exporteur","Geodaten aller Grundstücke für Ihre eigene Sorgfaltserklärung (<a href=\"geojson-traces-anleitung.html\">GeoJSON-Anleitung</a>)"),
           ("Sie sind Importeur","Exporteur oder Kooperative","Geodaten aller Grundstücke je Los"),
           ("Sie kaufen bei einem Importeur in der EU","Ihren Importeur","Keine Geodaten nötig, aber die Referenznummer seiner Sorgfaltserklärung (<a href=\"eudr-kaffee-roesterei.html\">Leitfaden zu den Rollen</a>)")],
 who_p="Viele Röstereien, die bei einem EU-Importeur kaufen, fragen die Geodaten trotzdem an. So sehen sie selbst, woher ihr Kaffee kommt. Eine Pflicht ist das für sie nicht.",
 steps_h="Was Sie für jedes Grundstück anfragen",
 steps=[("Produzent und Land","Name des Produzenten oder der Farm. Das Land als zweistelliger ISO-Code, z. B. CO, BR, PE."),
        ("Grundstück","Name oder Nummer jedes Grundstücks, auf dem Kaffee des Loses gewachsen ist. Besteht eine Farm aus getrennten Flächen, zählt jede Fläche einzeln."),
        ("Fläche","In Hektar, als Zahl, z. B. 2.4. Die Fläche entscheidet, ob ein Punkt genügt."),
        ("Lage","Bis 4 ha ein Punkt mit Breiten- und Längengrad, etwa vom Handy-GPS in der Mitte des Grundstücks. Über 4 ha die Grenze als Polygon: mit GPS abgehen oder auf einem Satellitenbild einzeichnen, als KML (<a href=\"google-earth-geojson-anleitung.html\">Google Earth</a>) oder GeoJSON. Immer WGS 84, mindestens 6 Nachkommastellen."),
        ("Erntezeitraum","Datum oder Zeitraum der Ernte, z. B. 10/2026 bis 01/2027. Die Sorgfaltserklärung verlangt Datum oder Zeitraum der Erzeugung."),
        ("Zuordnung zum Los","Welche Grundstücke zu welchem Los oder Kontrakt gehören. Bei gemischten Losen alle Grundstücke.")],
 tpl_h="Vorlagen für die E-Mail",
 tpl_p="Schreiben Sie in der Sprache Ihres Lieferanten. Ersetzen Sie die Angaben in eckigen Klammern. Schicken Sie die Tabelle unten als Anhang mit.",
 tpls=[("Deutsch",DE_MAIL),("Español (Spanisch)",ES),("Português (Portugiesisch)",PT)],
 ex_h="Vorlage: Tabelle für die Grundstücke",
 ex_p="Eine Zeile je Grundstück. Lassen Sie die Spaltennamen so stehen: Als CSV gespeichert, wandelt die <a href=\"de/geojson-validator.html\">GeoJSON-Prüfung</a> die Tabelle direkt in GeoJSON um. Für Grundstücke über 4 ha keine Zeile mit Punkt, sondern eine KML-Datei je Grundstück, benannt nach ProductionPlace. Name und Koordinaten sind ein Beispiel.",
 err_h="Häufige Probleme in den Antworten",
 err_cols=("Problem","Besser so"),
 errs=[("Ein Punkt für die ganze Farm","Ein Eintrag je Grundstück; über 4 ha ein Polygon"),
       ("Grad, Minuten, Sekunden (4°31'52\"N)","In Dezimalgrad umrechnen: 4.531187"),
       ("Nur 2 bis 4 Nachkommastellen (4.53)","Mindestens 6 Nachkommastellen, z. B. mit einer GPS-App neu messen"),
       ("Dorf oder Adresse statt Koordinaten","Ein Punkt auf dem Grundstück selbst"),
       ("Fläche in Manzanas, Cuadras oder Alqueires","Einheit erfragen und in Hektar umrechnen; die Größe dieser Einheiten schwankt je nach Region"),
       ("Karte als Foto oder PDF","KML- oder GeoJSON-Datei")],
 cta_h="Antworten kostenlos prüfen",cta_p="Laden Sie die Tabelle (CSV) oder die KML-Dateien in die GeoJSON-Prüfung. Sie wandelt sie in GeoJSON für TRACES um und zeigt Fehler. Die Prüfung läuft in Ihrem Browser, ohne Konto.",
 cta_a="Zur GeoJSON-Prüfung",cta_url="de/geojson-validator.html",
 faq_h="Häufige Fragen",
 faq=[("Muss ich als Rösterei, die beim EU-Importeur kauft, Geodaten anfordern?","Nein. Die Sorgfaltserklärung mit den Geodaten gibt der Importeur ab. Sie sammeln seine Referenznummer. Geodaten können Sie freiwillig anfragen."),
      ("Der Produzent hat kein GPS-Gerät. Was nun?","Ein Smartphone genügt. Viele kostenlose Apps zeigen Koordinaten mit 6 Nachkommastellen. Oder jemand mit Ortskenntnis zeichnet das Grundstück in Google Earth auf einem Satellitenbild ein."),
      ("Ersetzt eine Zertifizierung die Geodaten?","Nein. Eine Zertifizierung zeigt nicht automatisch, dass die EUDR eingehalten ist. Die Geolokalisierung jedes Grundstücks bleibt Teil der Sorgfaltserklärung."),
      ("Sind Namen und Koordinaten personenbezogene Daten?","Bei Einzelpersonen können sie es sein. Sagen Sie im Schreiben, wofür Sie die Daten brauchen und an wen sie gehen, und bewahren Sie sie geschützt auf."),
      ("Wie lange bewahre ich die Antworten auf?","Marktteilnehmer bewahren die Unterlagen ihrer Sorgfaltspflicht mindestens fünf Jahre auf."),
      ("Heißt das, dass der Kaffee entwaldungsfrei ist?","Nein. Geodaten zeigen nur, wo der Kaffee gewachsen ist. Ob dort nach dem 31. Dezember 2020 Wald verloren ging, ob legal erzeugt wurde und wie hoch das Risiko ist, sind eigene Schritte der Sorgfaltspflicht.")],
 src_h="Quellen",srcs=SRCS_DE,
 note="Stand: 14. Dezember 2026. Keine Rechtsberatung. Fragen oder Korrekturen: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
"en":dict(file="request-geolocation-from-producers.html",lang="en",loc="en_GB",camp="request_geodata",
 title="How to request geolocation data from producers: email and table template (EUDR) — EUDRzy",
 desc="What geolocation data to ask your producers for under the EUDR: email templates in English, Spanish and Portuguese and a table that converts to GeoJSON for TRACES (updated December 2026).",
 ogt="How to request geolocation data from producers: email and table template",ogd="What to ask for each plot – with emails in English, Spanish and Portuguese.",
 meta='Guide · Updated 14 December 2026 · <a href="geodaten-produzenten-anfordern.html" hreflang="de">Deutsch</a>',
 h1="How to request geolocation data from producers: email and table template",
 lead="Whoever first places coffee on the EU market needs the location of every plot where it was grown for the due diligence statement. Only the producer, the cooperative or the exporter has this data. Here is what to ask for, an email in English, Spanish and Portuguese and a table to fill in.",
 box=["For each plot: <b>name or number, area in hectares, location, harvest period</b>, plus producer and country.",
      "Up to 4 hectares a <b>point</b> is enough. Above that you need a <b>polygon</b>, the boundary.",
      "Coordinates in <b>WGS 84</b> (decimal degrees), with <b>at least 6 decimals</b>.",
      "Ask early: with the contract, not at delivery."],
 who_h="Who asks whom?",
 who_cols=("Your situation","Who you ask","What you need"),
 who_rows=[("You import yourself (direct trade)","Farm, cooperative or exporter","Geolocation of all plots for your own due diligence statement (<a href=\"geojson-traces-guide.html\">GeoJSON guide</a>)"),
           ("You are an importer","Exporter or cooperative","Geolocation of all plots per lot"),
           ("You buy from an importer in the EU","Your importer","No geolocation needed, but the reference number of their statement (<a href=\"eudr-coffee-roasters.html\">guide to the roles</a>)")],
 who_p="Many roasters who buy from an EU importer still ask for the geolocation data. It shows them where their coffee comes from. It is not an obligation for them.",
 steps_h="What to ask for each plot",
 steps=[("Producer and country","Name of the producer or farm. The country as a two-letter ISO code, e.g. CO, BR, PE."),
        ("Plot","Name or number of every plot where coffee in the lot was grown. If a farm has separate pieces of land, each one counts on its own."),
        ("Area","In hectares, as a number, e.g. 2.4. The area decides whether a point is enough."),
        ("Location","Up to 4 ha, a point with latitude and longitude, for example from a phone GPS in the middle of the plot. Above 4 ha, the boundary as a polygon: walk it with GPS or draw it on a satellite image, as KML (<a href=\"google-earth-to-geojson-guide.html\">Google Earth</a>) or GeoJSON. Always WGS 84, at least 6 decimals."),
        ("Harvest period","Date or period of the harvest, e.g. 10/2026 to 01/2027. The due diligence statement asks for the date or time range of production."),
        ("Link to the lot","Which plots belong to which lot or contract. For blended lots, all plots.")],
 tpl_h="Email templates",
 tpl_p="Write in your supplier's language. Replace the details in square brackets. Attach the table below.",
 tpls=[("English",EN_MAIL),("Español (Spanish)",ES),("Português (Portuguese)",PT)],
 ex_h="Template: table for the plots",
 ex_p="One row per plot. Keep the column names as they are: saved as CSV, the table converts straight to GeoJSON in the <a href=\"geojson-validator.html\">GeoJSON validator</a>. For plots above 4 ha, no row with a point but one KML file per plot, named after ProductionPlace. Name and coordinates are an example.",
 err_h="Common problems in the replies",
 err_cols=("Problem","Better"),
 errs=[("One point for the whole farm","One entry per plot; a polygon above 4 ha"),
       ("Degrees, minutes, seconds (4°31'52\"N)","Convert to decimal degrees: 4.531187"),
       ("Only 2 to 4 decimals (4.53)","At least 6 decimals, e.g. measure again with a GPS app"),
       ("Village or address instead of coordinates","A point on the plot itself"),
       ("Area in manzanas, cuadras or alqueires","Ask for the unit and convert to hectares; these units vary by region"),
       ("Map as a photo or PDF","KML or GeoJSON file")],
 cta_h="Check the replies for free",cta_p="Load the table (CSV) or the KML files into the GeoJSON validator. It converts them to GeoJSON for TRACES and shows errors. The check runs in your browser, no account needed.",
 cta_a="Open the GeoJSON validator",cta_url="geojson-validator.html",
 faq_h="Frequently asked questions",
 faq=[("As a roaster buying from an EU importer, do I have to request geolocation data?","No. The importer files the due diligence statement with the geolocation. You collect their reference number. You can ask for geolocation data voluntarily."),
      ("The producer has no GPS device. What now?","A smartphone is enough. Many free apps show coordinates with 6 decimals. Or someone who knows the land draws the plot on a satellite image in Google Earth."),
      ("Does certification replace the geolocation data?","No. Certification does not automatically show that the EUDR is met. The geolocation of every plot is still part of the due diligence statement."),
      ("Are names and coordinates personal data?","For individual farmers they can be. Say in your message what you need the data for and who gets it, and store it securely."),
      ("How long do I keep the replies?","Operators keep their due diligence records for at least five years."),
      ("Does this mean the coffee is deforestation-free?","No. Geolocation only shows where the coffee was grown. Whether forest was lost there after 31 December 2020, whether it was produced legally and how high the risk is are separate steps of due diligence.")],
 src_h="Sources",srcs=SRCS_EN,
 note="Updated 14 December 2026. Not legal advice. Questions or corrections: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
}
dfile=L["de"]["file"]; efile=L["en"]["file"]
for k,d in L.items():
    de=d["lang"]=="de"
    faqld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in d["faq"]]}
    art={"@context":"https://schema.org","@type":"Article","headline":d["h1"],"inLanguage":d["lang"],"dateModified":"2026-12-14","author":{"@type":"Organization","name":"EUDRzy-Team","url":"https://eudrzy.com/method.html"},"publisher":{"@type":"Organization","name":"EUDRzy"}}
    camp=d["camp"]
    tpls=''.join(f'<h3 class="tpl">{t}</h3>\n<pre>{H.escape(x)}</pre>\n' for t,x in d['tpls'])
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
<h2>{d['who_h']}</h2>
<table><thead><tr>{''.join(f'<th>{c}</th>' for c in d['who_cols'])}</tr></thead><tbody>
{''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in d['who_rows'])}
</tbody></table>
<p>{d['who_p']}</p>
<h2>{d['steps_h']}</h2>
<ol class="steps">
{''.join(f'<li><b>{t}.</b> {p}</li>' for t,p in d['steps'])}
</ol>
<h2>{d['tpl_h']}</h2>
<p>{d['tpl_p']}</p>
{tpls}<h2>{d['ex_h']}</h2>
<p>{d['ex_p']}</p>
<pre class="mono csv">{H.escape(CSV)}</pre>
<h2>{d['err_h']}</h2>
<table><thead><tr><th>{d['err_cols'][0]}</th><th>{d['err_cols'][1]}</th></tr></thead><tbody>
{''.join(f'<tr><td>{H.escape(a)}</td><td>{H.escape(b)}</td></tr>' for a,b in d['errs'])}
</tbody></table>
<div class="cta"><h3 style="margin:0 0 .4rem">{d['cta_h']}</h3><p style="margin:0 0 .8rem">{d['cta_p']}</p><a class="btn" href="{d['cta_url']}?utm_source=guide&amp;utm_medium=web&amp;utm_campaign={camp}">{d['cta_a']}</a></div>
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
