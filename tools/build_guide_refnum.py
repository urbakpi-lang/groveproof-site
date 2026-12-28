import json, re, sys, html as H
# Guida (a): Referenznummer der Sorgfaltserklärung / DDS reference number
# Uso: python3 tools/build_guide_refnum.py [cartella del sito] [cartella di uscita]
SITE=(sys.argv[1] if len(sys.argv)>1 else ".").rstrip("/")+"/"
OUT=(sys.argv[2] if len(sys.argv)>2 else SITE).rstrip("/")+"/"
src=open(SITE+"eudr-kaffee-roesterei.html").read()
style=re.search(r'<style>.*?</style>',src,re.S).group(0)
style=style.replace('</style>','.guide pre{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:1rem;overflow:auto;font-size:.82rem;line-height:1.5}\n.guide table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}.guide th,.guide td{text-align:left;border-bottom:1px solid var(--line);padding:.5rem .4rem;vertical-align:top;overflow-wrap:anywhere;hyphens:auto}\n</style>')
SRCS_DE=[("Verordnung (EU) 2023/1115 (EUDR)","https://eur-lex.europa.eu/eli/reg/2023/1115/oj"),
 ("Verordnung (EU) 2025/2650 (Änderung, u. a. neuer Art. 5)","https://eur-lex.europa.eu/eli/reg/2025/2650/oj"),
 ("Rat der EU: Text der Änderungsverordnung (PE-60/25), Art. 5 und Erwägungsgrund 6","https://data.consilium.europa.eu/doc/document/PE-60-2025-INIT/en/pdf"),
 ("Europäische Kommission: Rollen und Pflichten nach der EUDR","https://green-forum.ec.europa.eu/nature-and-biodiversity/deforestation-regulation-implementation/roles-and-responsibilities_en")]
SRCS_EN=[("Regulation (EU) 2023/1115 (EUDR)","https://eur-lex.europa.eu/eli/reg/2023/1115/oj"),
 ("Regulation (EU) 2025/2650 (amendment, incl. new Art. 5)","https://eur-lex.europa.eu/eli/reg/2025/2650/oj"),
 ("Council of the EU: text of the amending regulation (PE-60/25), Art. 5 and recital 6","https://data.consilium.europa.eu/doc/document/PE-60-2025-INIT/en/pdf"),
 ("European Commission: roles and responsibilities under the EUDR","https://green-forum.ec.europa.eu/nature-and-biodiversity/deforestation-regulation-implementation/roles-and-responsibilities_en")]
L={
"de":dict(file="referenznummer-sorgfaltserklaerung.html",lang="de",loc="de_DE",
 title="Referenznummer der Sorgfaltserklärung: Was Röstereien aufbewahren müssen (EUDR) — EUDRzy",
 desc="Welche Rösterei muss die Referenznummer der Sorgfaltserklärung sammeln, was gehört dazu, wie lange aufbewahren? Mit Rollen-Tabelle, Vorlage und Quellen (Stand Dezember 2026).",
 ogt="Referenznummer der Sorgfaltserklärung: Was Röstereien aufbewahren müssen",ogd="Wer sammelt, was dazugehört, fünf Jahre Aufbewahrung – mit Vorlage.",
 meta='Anleitung · Stand: 22. Dezember 2026 · <a href="dds-reference-number.html" hreflang="en">English</a>',
 h1="Referenznummer der Sorgfaltserklärung: Was Röstereien aufbewahren müssen",
 lead="Die meisten Röstereien kaufen Rohkaffee bei einem Importeur in der EU. Sie geben dann keine eigene Sorgfaltserklärung ab. Eine Pflicht bleibt aber: die Referenznummer der Erklärung Ihres Importeurs sammeln und aufbewahren. Diese Anleitung zeigt, wer das betrifft, was Sie ablegen und wie lange.",
 box=["Die Nummer sammelt nur der <b>erste nachgelagerte Marktteilnehmer oder Händler</b> nach dem Importeur.",
      "Aufbewahren: <b>mindestens fünf Jahre</b>, zusammen mit Angaben zu Lieferanten und Abnehmern.",
      "Weitergeben an Ihre Kunden müssen Sie die Nummer <b>nicht</b>.",
      "Gilt ab <b>30. Dezember 2026</b>, nach dem Wortlaut der Verordnung auch für kleine Röstereien, die bei einem EU-Importeur kaufen. Der Aufschub bis 30. Juni 2027 gilt nur für Kleinst- und Kleinunternehmen, die selbst einführen."],
 who_h="Betrifft das Ihre Rösterei?",
 who_cols=("Wie Sie einkaufen","Ihre Rolle","Was Sie tun"),
 who_rows=[("Bei einem Importeur in der EU","Erster nachgelagerter Marktteilnehmer","Referenznummer sammeln, mit Lieferanten- und Kundenangaben fünf Jahre aufbewahren"),
           ("Bei einer anderen Rösterei oder einem Händler, der selbst nicht importiert","Weiter hinten in der Kette","Keine Referenznummer; Angaben zu direkten Lieferanten und Abnehmern aufbewahren"),
           ("Direkt im Ursprungsland, Sie importieren selbst","Marktteilnehmer","Eigene Sorgfaltserklärung abgeben (<a href=\"geojson-traces-anleitung.html\">GeoJSON-Anleitung</a>)")],
 who_p="Kauft ein Importeur bei einem Kleinst- oder Kleinerzeuger, gibt es statt der Referenznummer eine <b>Kennung der vereinfachten Erklärung</b>. Sie wird genauso gesammelt und aufbewahrt.",
 steps_h="Was Sie für jede Lieferung ablegen",
 steps=[("Referenznummer","Die Nummer der Sorgfaltserklärung (oder die Kennung der vereinfachten Erklärung), die zum gelieferten Kaffee gehört. Bitten Sie den Importeur, sie auf Rechnung oder Lieferschein zu schreiben, am besten je Los."),
        ("Lieferant","Name, Postanschrift und E-Mail des Importeurs, von dem Sie gekauft haben."),
        ("Ware","Beschreibung, Zolltarifnummer (z. B. 0901 11 Rohkaffee), Menge, Lieferdatum, Los- oder Kontraktnummer."),
        ("Abnehmer","Name und Anschrift der Händler und Unternehmen, an die Sie Ihren Kaffee verkaufen. Verbraucher müssen Sie nicht erfassen."),
        ("Belege","Rechnung, Lieferschein und gegebenenfalls Mails des Importeurs zur Nummer, im selben Ordner oder Register."),
        ("Aufbewahren","Mindestens fünf Jahre, so geordnet, dass Sie eine Anfrage der Behörde (in Deutschland: BLE) schnell beantworten können.")],
 ex_h="Vorlage: Register der Referenznummern",
 ex_p="Eine Zeile je Lieferung genügt. Spalten zum Kopieren in eine Tabelle:",
 ex="Lieferdatum | Los / Kontrakt | Lieferant (Name, Anschrift, E-Mail) | Ware, Zolltarifnummer | Menge (kg) | Referenznummer oder Kennung | Beleg (Rechnung Nr.) | Verkauft an (Händler/Unternehmen)\n2027-01-14 | Lot CO-2231 | Beispiel Kaffeeimport GmbH, Hamburg, info@... | Rohkaffee, 0901 11 | 1.380 | (Nummer aus der Rechnung) | RE-48812 | Café Beispiel, Leipzig",
 err_h="Häufige Lücken",
 err_cols=("Lücke","Besser so"),
 errs=[("Nummer nur in einer E-Mail","In Register und Ordner zum Los ablegen"),
       ("Eine Nummer für alle Lieferungen des Jahres","Je Lieferung die passende Nummer; mehrere Nummern pro Los sind möglich"),
       ("Importeur nennt keine Nummer","Schriftlich nachfragen und die Anfrage aufbewahren"),
       ("Nur Lieferanten erfasst","Auch die Abnehmer (Händler, Gastronomie, Wiederverkäufer) erfassen")],
 cta_h="Referenznummern digital führen",cta_p="Die kostenlose EUDR-Checkliste für Röstereien hilft, Rolle, Referenznummern und Lieferantenangaben Schritt für Schritt zu ordnen.",
 cta_a="Zur Checkliste",cta_url="eudr-checkliste.html",
 faq_h="Häufige Fragen",
 faq=[("Muss ich die Referenznummer in TRACES eingeben?","Nein. Nachgelagerte Kleinst-, Klein- und mittlere Unternehmen registrieren sich nicht im Informationssystem. Große nachgelagerte Unternehmen registrieren sich, reichen aber keine Erklärungen ein."),
      ("Muss ich die Nummer an meine Kunden weitergeben?","Nein. Seit der Änderung durch Verordnung (EU) 2025/2650 sammelt nur der erste nachgelagerte Marktteilnehmer oder Händler die Nummern. Ihre Kunden erfassen nur Sie als Lieferanten."),
      ("Wie lange muss ich die Angaben aufbewahren?","Mindestens fünf Jahre."),
      ("Gilt das auch für löslichen Kaffee?","Löslicher Kaffee kommt erst ab 30. Dezember 2027 in den Anwendungsbereich (Delegierte Verordnung (EU) 2026/2102)."),
      ("Ist die Referenznummer ein Nachweis, dass der Kaffee entwaldungsfrei ist?","Nein. Sie zeigt nur, dass der Importeur eine Erklärung abgegeben hat. Erfahren Sie, dass ein Produkt die Anforderungen möglicherweise nicht erfüllt, müssen Sie Ihre Abnehmer und die Behörde informieren.")],
 src_h="Quellen",srcs=SRCS_DE,
 note="Stand: 22. Dezember 2026. Keine Rechtsberatung. Fragen oder Korrekturen: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
"en":dict(file="dds-reference-number.html",lang="en",loc="en_GB",
 title="DDS reference number: what coffee roasters must keep (EUDR) — EUDRzy",
 desc="Which roastery must collect the due diligence statement reference number, what goes with it and how long to keep it? With a roles table, template and sources (updated December 2026).",
 ogt="DDS reference number: what coffee roasters must keep",ogd="Who collects, what to file, five years of record keeping – with a template.",
 meta='Guide · Updated 22 December 2026 · <a href="referenznummer-sorgfaltserklaerung.html" hreflang="de">Deutsch</a>',
 h1="DDS reference number: what coffee roasters must keep",
 lead="Most roasters buy green coffee from an importer in the EU. They don't file their own due diligence statement. One duty remains: collect and keep the reference number of your importer's statement. This guide shows who it applies to, what to file and for how long.",
 box=["Only the <b>first downstream operator or trader</b> after the importer collects the number.",
      "Keep it for <b>at least five years</b>, together with supplier and buyer details.",
      "You do <b>not</b> need to pass the number on to your customers.",
      "Applies from <b>30 December 2026</b>, according to the text of the regulation also for small roasters buying from an EU importer. The delay to 30 June 2027 only covers micro and small companies that import themselves."],
 who_h="Does this apply to your roastery?",
 who_cols=("How you buy","Your role","What you do"),
 who_rows=[("From an importer in the EU","First downstream operator","Collect the reference number, keep it with supplier and buyer details for five years"),
           ("From another roaster or a trader who doesn't import","Further down the chain","No reference number; keep details of direct suppliers and buyers"),
           ("Directly at origin, you import yourself","Operator","File your own due diligence statement (<a href=\"geojson-traces-guide.html\">GeoJSON guide</a>)")],
 who_p="If the importer buys from a micro or small primary producer, you get a <b>simplified declaration identifier</b> instead of a reference number. You collect and keep it the same way.",
 steps_h="What to file for every delivery",
 steps=[("Reference number","The number of the due diligence statement (or the simplified declaration identifier) for the coffee delivered. Ask the importer to print it on the invoice or delivery note, ideally per lot."),
        ("Supplier","Name, postal address and email of the importer you bought from."),
        ("Goods","Description, HS code (e.g. 0901 11 green coffee), quantity, delivery date, lot or contract number."),
        ("Buyers","Name and address of the traders and businesses you sell your coffee to. Consumers don't need to be recorded."),
        ("Documents","Invoice, delivery note and any importer emails about the number, in the same folder or register."),
        ("Keep","At least five years, organised so you can answer a request from the competent authority quickly.")],
 ex_h="Template: reference number register",
 ex_p="One row per delivery is enough. Columns to copy into a spreadsheet:",
 ex="Delivery date | Lot / contract | Supplier (name, address, email) | Goods, HS code | Quantity (kg) | Reference number or identifier | Document (invoice no.) | Sold to (traders/businesses)\n2027-01-14 | Lot CO-2231 | Example Coffee Import Ltd, Antwerp, info@... | Green coffee, 0901 11 | 1,380 | (number from the invoice) | INV-48812 | Example Café, Leipzig",
 err_h="Common gaps",
 err_cols=("Gap","Better"),
 errs=[("Number only in an email","File it in the register and with the lot"),
       ("One number for all deliveries of the year","The matching number for each delivery; a lot can have several"),
       ("Importer gives no number","Ask in writing and keep the request"),
       ("Only suppliers recorded","Record buyers too (traders, cafés, resellers)")],
 cta_h="Keep reference numbers in order",cta_p="The free EUDR checklist for roasters helps you sort out your role, reference numbers and supplier details step by step.",
 cta_a="Open the checklist",cta_url="eudr-checklist.html",
 faq_h="Frequently asked questions",
 faq=[("Do I have to enter the reference number in TRACES?","No. Downstream micro, small and medium companies don't register in the information system. Large downstream companies register but don't submit statements."),
      ("Do I have to pass the number on to my customers?","No. Since the amendment by Regulation (EU) 2025/2650, only the first downstream operator or trader collects the numbers. Your customers only record you as their supplier."),
      ("How long do I have to keep the information?","At least five years."),
      ("Does this apply to soluble coffee?","Soluble coffee comes into scope only from 30 December 2027 (Delegated Regulation (EU) 2026/2102)."),
      ("Does the reference number prove the coffee is deforestation-free?","No. It only shows the importer filed a statement. If you learn that a product may not comply, you must inform your buyers and the competent authority.")],
 src_h="Sources",srcs=SRCS_EN,
 note="Updated 22 December 2026. Not legal advice. Questions or corrections: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
}
dfile=L["de"]["file"]; efile=L["en"]["file"]
for k,d in L.items():
    de=d["lang"]=="de"
    faqld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in d["faq"]]}
    art={"@context":"https://schema.org","@type":"Article","headline":d["h1"],"inLanguage":d["lang"],"dateModified":"2026-12-22","author":{"@type":"Organization","name":"EUDRzy-Team","url":"https://eudrzy.com/method.html"},"publisher":{"@type":"Organization","name":"EUDRzy"}}
    camp="referenznummer" if de else "reference_number"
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
<h2>{d['ex_h']}</h2>
<p>{d['ex_p']}</p>
<pre class="mono">{H.escape(d['ex'])}</pre>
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
