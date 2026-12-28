import json, re, sys, html as H
# Guida (d): EUDR für Kleinst- und Kleinunternehmen / EUDR for micro and small companies
# Uso: python3 tools/build_guide_kmu.py (dalla cartella del sito). Fonti verificate il 28/12/2026.
ROOT=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
SITE=(sys.argv[1] if len(sys.argv)>1 else ROOT).rstrip("/")+"/"
OUT=(sys.argv[2] if len(sys.argv)>2 else SITE).rstrip("/")+"/"
DATE="2026-12-28"
src=open(SITE+"eudr-kaffee-roesterei.html").read()
style=re.search(r'<style>.*?</style>',src,re.S).group(0)
style=style.replace('</style>','.guide table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}.guide th,.guide td{text-align:left;border-bottom:1px solid var(--line);padding:.5rem .4rem;vertical-align:top;overflow-wrap:anywhere;hyphens:auto}\n</style>')

U=dict(
 eudr="https://eur-lex.europa.eu/eli/reg/2023/1115/oj",
 amend="https://eur-lex.europa.eu/eli/reg/2025/2650/oj",
 acc="https://eur-lex.europa.eu/eli/dir/2013/34/oj",
 thr="https://eur-lex.europa.eu/eli/dir_del/2023/2775/oj",
 sme="https://green-forum.ec.europa.eu/nature-and-biodiversity/deforestation-regulation-implementation/factsheet-smes_en",
 a2m="https://trade.ec.europa.eu/access-to-markets/en/news/eudr-regulation-takes-effect-30-december-2026",
 taric="https://circabc.europa.eu/rest/download/17035dd6-15c9-41bb-8bcb-68d2c8169b21",
 com="https://environment.ec.europa.eu/news/groundbreaking-eu-deforestation-law-apply-end-year-2026-12-15_en",
 bgbl="https://www.recht.bund.de/eli/bund/bgbl-1/2026/421",
 ble="https://www.ble.de/DE/Themen/Wald-Holz/Entwaldungsfreie-Produkte/Aktuelles/Aktuelles.html")

L={
"de":dict(file="eudr-kleinunternehmen-30-juni-2027.html",lang="de",loc="de_DE",camp="kmu_2027",
 title="EUDR für Kleinst- und Kleinunternehmen: was bis 30. Juni 2027 zu tun ist — EUDRzy",
 desc="Gilt für Sie der 30. Juni 2027? Vier Fragen klären es. Dazu: Größenklassen, Zollcode Y141 bis 29. Juni 2027 und die Schritte bis zur ersten Sorgfaltserklärung (Stand Dezember 2026).",
 ogt="EUDR für Kleinst- und Kleinunternehmen: was bis 30. Juni 2027 zu tun ist",ogd="Vier Fragen zum Stichtag, Zollcode Y141 und die Schritte bis zur ersten Sorgfaltserklärung.",
 meta='Anleitung · Stand: 28. Dezember 2026 · <a href="eudr-micro-small-companies-june-2027.html" hreflang="en">English</a>',
 h1="EUDR für Kleinst- und Kleinunternehmen: was bis 30. Juni 2027 zu tun ist",
 lead="Die EU-Entwaldungsverordnung (EUDR) gilt ab dem 30. Dezember 2026. Kleinst- und Kleinunternehmen, die selbst einführen, haben bis zum 30. Juni 2027 Zeit. Aber nicht alle kleinen Betriebe. Diese Anleitung zeigt, ob der spätere Termin für Sie gilt und wie Sie die sechs Monate nutzen.",
 box=["Der 30. Juni 2027 gilt nur, wenn Sie <b>selbst einführen</b>, <b>Kleinst- oder Kleinunternehmen</b> sind und am <b>31. Dezember 2024</b> schon bestanden.",
      "Wer beim <b>EU-Importeur</b> kauft, hat ab dem <b>30. Dezember 2026</b> leichtere Pflichten, egal wie klein.",
      "Bis zum 29. Juni 2027 gibt es beim Zoll den Unterlagencode <b>Y141</b>.",
      "Ab dem 30. Juni 2027 braucht jede Einfuhr eine <b>Sorgfaltserklärung</b> mit Geodaten jedes Grundstücks."],
 q_h="Gilt der 30. Juni 2027 für Sie? Vier Fragen",
 q_p="Gehen Sie die Fragen der Reihe nach durch. Sobald eine Antwort in die rechte Spalte führt, gilt für Sie der 30. Dezember 2026.",
 q_cols=("Frage","Dann 30. Dezember 2026, wenn …"),
 qs=[("Bringen Sie den Kaffee, Kakao oder das Holz selbst in die EU, also als Importeur in der Zollanmeldung?","Nein: Sie kaufen bei einem Importeur in der EU. Dann sind Sie nachgelagert und haben leichtere Pflichten, siehe unten."),
     ("Ist Ihr Unternehmen ein Kleinst- oder Kleinunternehmen? (Tabelle unten)","Nein: Sie sind ein mittleres oder großes Unternehmen."),
     ("Bestand Ihr Unternehmen schon am 31. Dezember 2024?","Nein: Sie wurden 2025 oder später gegründet."),
     ("Geht es um Kaffee oder Kakao, nicht um Holzprodukte aus der früheren EU-Holzhandelsverordnung (EUTR)?","Nein: Für Holzprodukte aus dem EUTR-Anhang gibt es keinen späteren Termin.")],
 size_h="Wer ist Kleinst- oder Kleinunternehmen?",
 size_p="Die EUDR verweist auf die EU-Bilanzrichtlinie. Ein Unternehmen fällt in eine Klasse, wenn es am Bilanzstichtag <b>zwei der drei</b> Grenzen nicht überschreitet:",
 size_cols=("","Kleinst","Klein"),
 sizes=[("Bilanzsumme","bis 450.000 €","bis 5 Mio. €"),("Nettoumsatz","bis 900.000 €","bis 10 Mio. €"),("Beschäftigte im Jahresdurchschnitt","bis 10","bis 50")],
 size_after="Die Mitgliedstaaten dürfen die Werte für kleine Unternehmen höher ansetzen, bis 7,5 Mio. € Bilanzsumme und 15 Mio. € Umsatz. Klären Sie Ihre Einstufung im Zweifel mit Ihrer Steuerberatung.",
 zoll_h="Bis 29. Juni 2027: Einfuhr mit Code Y141",
 zoll=["Ab dem 30. Dezember 2026 prüft der Zoll bei Kaffee, Kakao und Holz eine EUDR-Angabe in der Zollanmeldung. Für Kleinst- und Kleinunternehmen, für die der 30. Juni 2027 gilt, ist der Unterlagencode <b>Y141</b> vorgesehen. Er gilt bis zum 29. Juni 2027.",
       "Ab dem 30. Juni 2027 gehört die Referenznummer Ihrer Sorgfaltserklärung mit dem Code <b>C716</b> in die Anmeldung. Fehlen Referenznummer und passender Code, wird die Einfuhr nicht zugelassen. Sprechen Sie den Code vorab mit Ihrem Zollagenten ab."],
 steps_h="Was bis zum 30. Juni 2027 zu tun ist",
 steps=[("Einstufung festhalten","Notieren Sie, warum der 30. Juni 2027 für Sie gilt: Größe, Gründungsdatum, Rolle als Importeur. Das hilft beim Zoll und bei Nachfragen der Behörde."),
  ("Lieferungen auflisten","Welche Kaffees oder Kakaos kommen ab Juli 2027 an? Von welchem Exporteur, aus welchem Land, von welchen Farmen oder Kooperativen?"),
  ("Geodaten anfordern","Für jedes Grundstück brauchen Sie einen Punkt (bis 4 Hektar) oder ein Polygon (über 4 Hektar), mit mindestens sechs Nachkommastellen. Fragen Sie früh: Kooperativen brauchen oft Wochen."),
  ("Dateien prüfen","Das EU-System nimmt GeoJSON. Prüfen Sie jede Datei vor dem Hochladen, zum Beispiel mit der <a href=\"de/geojson-validator.html\">GeoJSON-Prüfung</a>. Wie die Datei aufgebaut ist, zeigt die <a href=\"geojson-traces-anleitung.html\">GeoJSON-Anleitung</a>."),
  ("Risiko bewerten","Prüfen Sie, ob auf den Flächen nach dem 31. Dezember 2020 Wald verschwunden ist und ob der Anbau legal war. Bei mehr als vernachlässigbarem Risiko: weitere Belege einholen oder nicht einführen."),
  ("Im EU-Informationssystem registrieren","Legen Sie ein Konto im EUDR-Informationssystem (TRACES) an. Testen Sie die Eingabe einer Erklärung, bevor die erste Lieferung ansteht."),
  ("Erste Sorgfaltserklärung vor der Einfuhr","Ab dem 30. Juni 2027 reichen Sie die Erklärung ein, bevor die Ware in den freien Verkehr geht. Die Referenznummer geben Sie an Zollagent und Kunden weiter."),
  ("Unterlagen aufbewahren","Bewahren Sie Erklärungen, Geodaten und Belege mindestens fünf Jahre auf.")],
 simp_h="Die vereinfachte Erklärung: nicht für Importeure",
 simp=["Die Änderungsverordnung (EU) 2025/2650 hat eine vereinfachte, einmalige Erklärung eingeführt. Sie gilt für Kleinst- und Kleinprimärerzeuger: Betriebe, die ihre Erzeugnisse selbst anbauen, in einem Land mit geringem Risiko. Statt Geodaten genügt dort unter Umständen die Postanschrift.",
       "Für Röstereien und Händler, die Rohkaffee oder Kakao aus dem Ursprungsland einführen, gilt sie nicht. Sie haben den Kaffee nicht selbst angebaut."],
 down_h="Und wenn Sie beim EU-Importeur kaufen?",
 down=["Dann gilt der 30. Dezember 2026, auch für sehr kleine Betriebe. Die Pflichten sind aber leichter: Sie geben keine eigene Sorgfaltserklärung ab.",
       "Sind Sie der erste Käufer nach dem Importeur, bewahren Sie seine Daten und die Referenznummer seiner Sorgfaltserklärung mindestens fünf Jahre auf. Mehr dazu in der <a href=\"eudr-kaffee-roesterei.html\">EUDR-Anleitung für Röstereien</a>."],
 de_h="Deutschland: Durchführungsgesetz",
 de_p=["Das deutsche Durchführungsgesetz wurde am 23. Dezember 2026 im Bundesgesetzblatt verkündet (BGBl. 2026 I Nr. 421) und tritt am 30. Dezember 2026 in Kraft. Für Einfuhr und Ausfuhr ist die Bundesanstalt für Landwirtschaft und Ernährung (BLE) zuständig.",
       "Der Bundesrat hat gebeten, Straf- und Bußgeldvorschriften ein Jahr später anzuwenden. Das ist eine Bitte, kein Gesetz. Der Termin 30. Juni 2027 für Kleinst- und Kleinunternehmen ändert sich dadurch nicht."],
 err_h="Häufige Missverständnisse",err_cols=("Annahme","Richtig ist"),
 errs=[("„Wir sind klein, also gilt für uns der 30. Juni 2027.“","Nur wenn Sie selbst einführen und am 31. Dezember 2024 schon bestanden."),
  ("„Bis Juni 2027 müssen wir beim Zoll nichts angeben.“","Ab dem 30. Dezember 2026 braucht die Anmeldung den Code Y141 oder eine Referenznummer."),
  ("„Die Geodaten holen wir im Juni.“","Kooperativen brauchen oft Wochen. Fragen Sie jetzt für die Ernte, die 2027 ankommt."),
  ("„Die vereinfachte Erklärung gilt für alle kleinen Betriebe.“","Nur für Kleinst- und Kleinprimärerzeuger in Ländern mit geringem Risiko."),
  ("„Holz ist wie Kaffee.“","Holzprodukte aus dem EUTR-Anhang: 30. Dezember 2026, auch für kleine Betriebe.")],
 cta_h="Schritt für Schritt mit der Checkliste",cta_p="Die kostenlose Checkliste führt durch Rolle, Termine und Unterlagen. Ohne Konto.",
 cta_a="Zur EUDR-Checkliste",cta_url="eudr-checkliste.html",
 faq_h="Häufige Fragen",
 faq=[("Wir wurden im März 2025 gegründet und führen selbst ein. Welcher Termin gilt?","Der 30. Dezember 2026. Der spätere Termin gilt nur für Unternehmen, die am 31. Dezember 2024 schon als Kleinst- oder Kleinunternehmen bestanden."),
  ("Wir führen selbst ein und kaufen zusätzlich bei einem EU-Importeur. Was gilt?","Für die eigenen Einfuhren gilt als Kleinst- oder Kleinunternehmen der 30. Juni 2027. Für die Ware vom EU-Importeur gelten ab dem 30. Dezember 2026 die leichteren Pflichten für nachgelagerte Betriebe."),
  ("Wir sind eine Einzelperson ohne GmbH. Zählt das?","Ja. Die Regel nennt ausdrücklich auch natürliche Personen, wenn sie die Größengrenzen einhalten und am 31. Dezember 2024 schon tätig waren."),
  ("Dürfen wir vor dem 30. Juni 2027 schon Sorgfaltserklärungen abgeben?","Die Verordnung verbietet es nicht. Ob Ihr Zollagent dann C716 statt Y141 verwendet, klären Sie mit ihm."),
  ("Gilt der Aufschub auch für löslichen Kaffee?","Löslicher Kaffee fällt erst ab dem 30. Dezember 2027 unter die EUDR, für alle Unternehmensgrößen."),
  ("Ist eine Prüfung mit Satellitenbildern ein Nachweis?","Nein. Sie zeigt, ob auf einer Fläche nach 2020 Wald verloren ging. Legalität und Risikobewertung sind eigene Schritte. EUDRzy ist ein Screening, keine Rechtsberatung.")],
 src_h="Quellen",
 srcs=[("Verordnung (EU) 2023/1115 (EUDR)",U["eudr"]),("Verordnung (EU) 2025/2650: Art. 38 Abs. 3 (Termin 30. Juni 2027), Art. 4a (vereinfachte Erklärung), Art. 5 (nachgelagerte Betriebe)",U["amend"]),
  ("Richtlinie 2013/34/EU, Art. 3 (Größenklassen)",U["acc"]),("Delegierte Richtlinie (EU) 2023/2775 (neue Schwellenwerte)",U["thr"]),
  ("Europäische Kommission: EUDR-Factsheet für kleine Unternehmen (9. Dezember 2026)",U["sme"]),("Europäische Kommission, Access2Markets: EUDR gilt ab 30. Dezember 2026 (17. Dezember 2026)",U["a2m"]),
  ("Europäische Kommission: TARIC-Codes für die EUDR, Revision 1 (Y141, C716)",U["taric"]),("Europäische Kommission: Pressemitteilung vom 15. Dezember 2026",U["com"]),
  ("BGBl. 2026 I Nr. 421: Gesetz zur Neuregelung des Rechts über entwaldungsfreie Produkte",U["bgbl"]),("BLE: Entwaldungsfreie Produkte, Aktuelles",U["ble"])],
 note="Stand: 28. Dezember 2026. Keine Rechtsberatung. Fragen oder Korrekturen: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
"en":dict(file="eudr-micro-small-companies-june-2027.html",lang="en",loc="en_GB",camp="sme_2027",
 title="EUDR for micro and small companies: what to do by 30 June 2027 — EUDRzy",
 desc="Does the 30 June 2027 date apply to you? Four questions settle it. Plus: size thresholds, customs code Y141 until 29 June 2027 and the steps to your first due diligence statement (updated December 2026).",
 ogt="EUDR for micro and small companies: what to do by 30 June 2027",ogd="Four questions on the date, customs code Y141 and the steps to your first due diligence statement.",
 meta='Guide · Updated 28 December 2026 · <a href="eudr-kleinunternehmen-30-juni-2027.html" hreflang="de">Deutsch</a>',
 h1="EUDR for micro and small companies: what to do by 30 June 2027",
 lead="The EU Deforestation Regulation (EUDR) applies from 30 December 2026. Micro and small companies that import themselves have until 30 June 2027. But not every small business does. This guide shows whether the later date applies to you and how to use the six months.",
 box=["30 June 2027 applies only if you <b>import yourself</b>, are a <b>micro or small company</b> and already existed on <b>31 December 2024</b>.",
      "If you buy from an <b>EU importer</b>, lighter duties apply from <b>30 December 2026</b>, however small you are.",
      "Until 29 June 2027, customs has document code <b>Y141</b>.",
      "From 30 June 2027, every import needs a <b>due diligence statement</b> with the geolocation of each plot."],
 q_h="Does 30 June 2027 apply to you? Four questions",
 q_p="Go through the questions in order. As soon as an answer leads to the right-hand column, 30 December 2026 applies to you.",
 q_cols=("Question","30 December 2026 applies if …"),
 qs=[("Do you bring the coffee, cocoa or wood into the EU yourself, as the importer on the customs declaration?","No: you buy from an importer in the EU. Then you are downstream and have lighter duties, see below."),
     ("Is your company a micro or small company? (table below)","No: you are a medium-sized or large company."),
     ("Did your company already exist on 31 December 2024?","No: you were founded in 2025 or later."),
     ("Is it coffee or cocoa, not wood products from the former EU Timber Regulation (EUTR)?","No: wood products from the EUTR annex get no later date.")],
 size_h="Who counts as a micro or small company?",
 size_p="The EUDR refers to the EU Accounting Directive. A company falls into a class if, on its balance sheet date, it does not exceed <b>two of the three</b> limits:",
 size_cols=("","Micro","Small"),
 sizes=[("Balance sheet total","up to €450,000","up to €5 million"),("Net turnover","up to €900,000","up to €10 million"),("Average number of employees","up to 10","up to 50")],
 size_after="Member States may set higher limits for small companies, up to €7.5 million balance sheet and €15 million turnover. If in doubt, check your class with your accountant.",
 zoll_h="Until 29 June 2027: imports with code Y141",
 zoll=["From 30 December 2026, customs checks for an EUDR entry on declarations for coffee, cocoa and wood. For micro and small companies to which 30 June 2027 applies, document code <b>Y141</b> is provided. It is valid until 29 June 2027.",
       "From 30 June 2027, the reference number of your due diligence statement goes on the declaration with code <b>C716</b>. Without a reference number and the right code, the import is not allowed. Agree the code with your customs agent beforehand."],
 steps_h="What to do by 30 June 2027",
 steps=[("Record your classification","Write down why 30 June 2027 applies to you: size, founding date, role as importer. This helps with customs and with questions from the authority."),
  ("List your shipments","Which coffees or cocoas arrive from July 2027? From which exporter, which country, which farms or cooperatives?"),
  ("Request geolocation","For each plot you need a point (up to 4 hectares) or a polygon (over 4 hectares), with at least six decimals. Ask early: cooperatives often need weeks."),
  ("Check the files","The EU system takes GeoJSON. Check every file before uploading, for example with the <a href=\"geojson-validator.html\">GeoJSON validator</a>. The <a href=\"geojson-traces-guide.html\">GeoJSON guide</a> shows how the file is built."),
  ("Assess the risk","Check whether forest was lost on the plots after 31 December 2020 and whether production was legal. If the risk is more than negligible: get more evidence or do not import."),
  ("Register in the EU information system","Create an account in the EUDR information system (TRACES). Try entering a statement before the first shipment is due."),
  ("First due diligence statement before import","From 30 June 2027 you submit the statement before the goods are released for free circulation. Pass the reference number to your customs agent and your customers."),
  ("Keep the records","Keep statements, geolocation and evidence for at least five years.")],
 simp_h="The simplified declaration: not for importers",
 simp=["Amending Regulation (EU) 2025/2650 introduced a simplified, one-off declaration. It is for micro and small primary operators: businesses that grow their own products in a low-risk country. There, the postal address can in some cases replace geolocation.",
       "It does not apply to roasters and traders that import green coffee or cocoa from the country of origin. They did not grow the coffee themselves."],
 down_h="And if you buy from an EU importer?",
 down=["Then 30 December 2026 applies, even to very small businesses. The duties are lighter, though: you do not file your own due diligence statement.",
       "If you are the first buyer after the importer, keep their details and the reference number of their due diligence statement for at least five years. More in the <a href=\"eudr-coffee-roasters.html\">EUDR guide for coffee roasters</a>."],
 de_h=None,de_p=None,
 err_h="Common misunderstandings",err_cols=("Assumption","In fact"),
 errs=[("“We are small, so 30 June 2027 applies to us.”","Only if you import yourself and already existed on 31 December 2024."),
  ("“Until June 2027 we declare nothing at customs.”","From 30 December 2026 the declaration needs code Y141 or a reference number."),
  ("“We'll get the geolocation in June.”","Cooperatives often need weeks. Ask now for the harvest arriving in 2027."),
  ("“The simplified declaration is for all small businesses.”","Only for micro and small primary operators in low-risk countries."),
  ("“Wood works like coffee.”","Wood products from the EUTR annex: 30 December 2026, also for small businesses.")],
 cta_h="Step by step with the checklist",cta_p="The free checklist walks you through role, dates and records. No account needed.",
 cta_a="Open the EUDR checklist",cta_url="eudr-checklist.html",
 faq_h="Frequently asked questions",
 faq=[("We were founded in March 2025 and import ourselves. Which date applies?","30 December 2026. The later date applies only to companies that already existed as micro or small companies on 31 December 2024."),
  ("We import ourselves and also buy from an EU importer. What applies?","For your own imports, as a micro or small company, 30 June 2027. For goods from the EU importer, the lighter downstream duties apply from 30 December 2026."),
  ("We are a sole trader, not a limited company. Does that count?","Yes. The rule expressly includes natural persons, if they stay within the size limits and were already active on 31 December 2024."),
  ("May we file due diligence statements before 30 June 2027?","The Regulation does not forbid it. Whether your customs agent then uses C716 instead of Y141 is something to agree with them."),
  ("Does the later date also apply to instant coffee?","Instant coffee only comes under the EUDR from 30 December 2027, for companies of every size."),
  ("Is a satellite check proof?","No. It shows whether forest was lost on a plot after 2020. Legality and the risk assessment are separate steps. EUDRzy is a screening, not legal advice.")],
 src_h="Sources",
 srcs=[("Regulation (EU) 2023/1115 (EUDR)",U["eudr"]),("Regulation (EU) 2025/2650: Art. 38(3) (30 June 2027), Art. 4a (simplified declaration), Art. 5 (downstream operators and traders)",U["amend"]),
  ("Directive 2013/34/EU, Art. 3 (size classes)",U["acc"]),("Delegated Directive (EU) 2023/2775 (new thresholds)",U["thr"]),
  ("European Commission: EUDR factsheet for small businesses (9 December 2026)",U["sme"]),("European Commission, Access2Markets: EUDR applies from 30 December 2026 (17 December 2026)",U["a2m"]),
  ("European Commission: TARIC codes for the EUDR, revision 1 (Y141, C716)",U["taric"]),("European Commission: news of 15 December 2026",U["com"])],
 note="Updated 28 December 2026. Not legal advice. Questions or corrections: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>"),
}
dfile=L["de"]["file"]; efile=L["en"]["file"]
for d in L.values():
    de=d["lang"]=="de"
    faqld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in d["faq"]]}
    art={"@context":"https://schema.org","@type":"Article","headline":d["h1"],"inLanguage":d["lang"],"dateModified":DATE,"author":{"@type":"Organization","name":"EUDRzy-Team","url":"https://eudrzy.com/method.html"},"publisher":{"@type":"Organization","name":"EUDRzy"}}
    P=lambda xs:''.join(f'<p>{x}</p>\n' for x in xs)
    T=lambda cols,rows:'<table><thead><tr>'+''.join(f'<th>{c}</th>' for c in cols)+'</tr></thead><tbody>\n'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>\n' for r in rows)+'</tbody></table>\n'
    desec=f"<h2>{d['de_h']}</h2>\n{P(d['de_p'])}" if d['de_h'] else ""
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
<h2>{d['q_h']}</h2>
<p>{d['q_p']}</p>
{T(d['q_cols'],d['qs'])}<h2>{d['size_h']}</h2>
<p>{d['size_p']}</p>
{T(d['size_cols'],d['sizes'])}<p>{d['size_after']}</p>
<h2>{d['zoll_h']}</h2>
{P(d['zoll'])}<h2>{d['steps_h']}</h2>
<ol class="steps">
{''.join(f'<li><b>{t}.</b> {p}</li>' for t,p in d['steps'])}
</ol>
<h2>{d['simp_h']}</h2>
{P(d['simp'])}<h2>{d['down_h']}</h2>
{P(d['down'])}{desec}<h2>{d['err_h']}</h2>
{T(d['err_cols'],[(H.escape(a),H.escape(b)) for a,b in d['errs']])}<div class="cta"><h3 style="margin:0 0 .4rem">{d['cta_h']}</h3><p style="margin:0 0 .8rem">{d['cta_p']}</p><a class="btn" href="{d['cta_url']}?utm_source=guide&amp;utm_medium=web&amp;utm_campaign={d['camp']}">{d['cta_a']}</a></div>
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
