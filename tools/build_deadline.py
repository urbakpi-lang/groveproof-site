"""Guida «EUDR dal 30 dicembre 2026: cosa devi fare» in 6 lingue (12/12/2026).

Pagina breve: le date, la scelta in 2 domande (stessi testi della home, roles_texts.py), domande frequenti
(anche come FAQPage per Google), un pulsante. Uso: python3 tools/build_deadline.py (dalla cartella del sito).
Fonti: Reg. (UE) 2023/1115 come modificato dal Reg. (UE) 2025/2650 (art. 4a, 5, 25, 38); Reg. delegato (UE)
2026/2102 (allegato I); revisione COM(2026) 191 del 4/5/2026. Verificato il 28/12/2026. Non è consulenza legale.
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inject_roles
from roles_texts import GUIDE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
NAMES = {"en": "English", "de": "Deutsch", "it": "Italiano", "fr": "Français", "es": "Español", "pl": "Polski"}
LOC = {"en": "en_GB", "de": "de_DE", "it": "it_IT", "fr": "fr_FR", "es": "es_ES", "pl": "pl_PL"}
HOME = {"en": "/", "de": "/de/", "it": "/it/", "fr": "/fr/", "es": "/es/", "pl": "/pl/"}
PAGES = {l: {k: ("/%s.html" % k if l == "en" else "/%s/%s.html" % (l, k)) for k in ("coffee", "cocoa", "wood")} for l in NAMES}

T = {
 "it": dict(
  title="EUDR dal 30 dicembre 2026: cosa devi fare (caffè, cacao, legno)",
  desc="Dal 30 dicembre 2026 si applica l'EUDR. Le date, cosa deve fare chi produce, compra o importa caffè, cacao e legno, e una verifica satellitare gratuita.",
  meta="Guida · Aggiornata il 28 dicembre 2026",
  h1="EUDR dal 30 dicembre 2026: cosa devi fare",
  intro="Dal 30 dicembre 2026 il regolamento UE sulla deforestazione (EUDR) comincia ad applicarsi. Qui trovi in breve cosa cambia per chi produce, compra o importa caffè, cacao e legno.",
  h_dates="Le date da ricordare",
  dates=[("31 dicembre 2020", "Data limite: il prodotto non deve venire da terreni disboscati dopo questo giorno. Vale per tutti."),
         ("30 dicembre 2026", "Iniziano gli obblighi per le medie e grandi imprese, per chi compra nell'UE e rivende o trasforma, e per il legno già soggetto al vecchio regolamento UE sul legname."),
         ("30 giugno 2027", "Iniziano gli obblighi per le micro e piccole imprese che producono o importano (se esistevano già al 31 dicembre 2024)."),
         ("30 dicembre 2027", "Caffè solubile e altri prodotti aggiunti all'elenco nel 2026.")],
  h_faq="Domande frequenti",
  faq=[("La scadenza verrà rinviata?", "Al 28 dicembre 2026 non abbiamo trovato nessuna proposta ufficiale di un nuovo rinvio. Il 15 dicembre 2026 la Commissione ha confermato l'avvio dal 30 dicembre. Il 4 maggio 2026 la Commissione ha fatto la revisione prevista senza proporre modifiche al testo. Controlliamo le novità ogni settimana."),
       ("Esiste un certificato EUDR?", "No. Non c'è un certificato ufficiale. Contano la dichiarazione (di dovuta diligenza o semplificata) e i documenti che la sostengono."),
       ("Cos'è il numero di riferimento?", "Chi presenta una dichiarazione nel sistema UE riceve un numero. Chi compra direttamente da quell'impresa lo conserva per 5 anni, insieme ai dati di fornitori e clienti."),
       ("Cos'è la dichiarazione semplificata?", "È per i micro e piccoli produttori di un Paese a basso rischio, come quelli dell'UE, che vendono ciò che producono. Si presenta una volta sola, con nome, indirizzo, prodotto e quantità stimata per anno. Basta l'indirizzo dei terreni, senza coordinate."),
       ("Cosa succede se non faccio nulla?", "Le sanzioni le fissa ogni Stato dell'UE: multe che possono arrivare almeno al 4% del fatturato annuo nell'UE, confisca della merce e dei ricavi, esclusione temporanea dagli appalti pubblici.")],
  cta_h="Verifica gratis i tuoi appezzamenti", cta_p="Controllo satellitare della deforestazione dopo il 2020, senza account e senza costi. Scegli il tuo prodotto:",
  prod=("Caffè", "Cacao", "Legno"),
  src_h="Fonti", note="Sintesi semplificata, non è consulenza legale. Aggiornata il 28 dicembre 2026."),
 "en": dict(
  title="EUDR from 30 December 2026: what you need to do (coffee, cocoa, wood)",
  desc="The EUDR applies from 30 December 2026. Key dates, what producers, buyers and importers of coffee, cocoa and wood must do, and a free satellite check.",
  meta="Guide · Updated 28 December 2026",
  h1="EUDR from 30 December 2026: what you need to do",
  intro="On 30 December 2026 the EU Deforestation Regulation (EUDR) starts to apply. Here is, in short, what changes for those who produce, buy or import coffee, cocoa and wood.",
  h_dates="Dates to remember",
  dates=[("31 December 2020", "Cut-off date: the product must not come from land deforested after this day. Applies to everyone."),
         ("30 December 2026", "Obligations start for medium and large companies, for those who buy in the EU and resell or process, and for wood already covered by the old EU Timber Regulation."),
         ("30 June 2027", "Obligations start for micro and small companies that produce or import (if they already existed on 31 December 2024)."),
         ("30 December 2027", "Soluble coffee and other products added to the list in 2026.")],
  h_faq="Frequently asked questions",
  faq=[("Will the deadline be postponed?", "As of 28 December 2026 we have found no official proposal for another postponement. On 15 December 2026 the Commission confirmed the start from 30 December. On 4 May 2026 the Commission carried out the planned review without proposing changes to the text. We check for news every week."),
       ("Is there an EUDR certificate?", "No. There is no official certificate. What counts is the statement (due diligence or simplified) and the documents behind it."),
       ("What is the reference number?", "Whoever files a statement in the EU system receives a number. Those who buy directly from that company keep it for 5 years, together with supplier and customer details."),
       ("What is the simplified declaration?", "It is for micro and small producers in a low-risk country, such as EU countries, who sell what they produce. It is filed only once, with name, address, product and estimated yearly quantity. The address of the land is enough, no coordinates."),
       ("What happens if I do nothing?", "Each EU country sets the penalties: fines whose maximum must reach at least 4% of annual EU turnover, confiscation of goods and revenues, temporary exclusion from public contracts. In Germany, the implementing act of 21 December 2026 (BGBl. 2026 I No. 421) enters into force on 30 December 2026. The Federal Office for Agriculture and Food (BLE) is responsible for imports and exports.")],
  cta_h="Check your plots for free", cta_p="Satellite check for deforestation after 2020, no account and no cost. Choose your product:",
  prod=("Coffee", "Cocoa", "Wood"),
  src_h="Sources", note="Simplified summary, not legal advice. Updated 28 December 2026."),
 "de": dict(
  title="EUDR ab 30. Dezember 2026: Was Sie tun müssen (Kaffee, Kakao, Holz)",
  desc="Ab 30. Dezember 2026 gilt die EUDR. Die Daten, was Erzeuger, Käufer und Importeure von Kaffee, Kakao und Holz tun müssen, und ein kostenloser Satellitencheck.",
  meta="Leitfaden · Stand: 28. Dezember 2026",
  h1="EUDR ab 30. Dezember 2026: Was Sie tun müssen",
  intro="Ab dem 30. Dezember 2026 gilt die EU-Entwaldungsverordnung (EUDR). Hier steht kurz, was sich für alle ändert, die Kaffee, Kakao und Holz erzeugen, kaufen oder einführen.",
  h_dates="Die wichtigen Daten",
  dates=[("31. Dezember 2020", "Stichtag: Das Erzeugnis darf nicht von Flächen stammen, die nach diesem Tag entwaldet wurden. Gilt für alle."),
         ("30. Dezember 2026", "Die Pflichten beginnen für mittlere und große Unternehmen, für alle, die in der EU kaufen und weiterverkaufen oder verarbeiten, und für Holz, das schon unter die alte EU-Holzhandelsverordnung fiel."),
         ("30. Juni 2027", "Die Pflichten beginnen für Kleinst- und Kleinunternehmen, die erzeugen oder einführen (wenn sie schon am 31. Dezember 2024 bestanden)."),
         ("30. Dezember 2027", "Löslicher Kaffee und weitere 2026 in die Liste aufgenommene Erzeugnisse.")],
  h_faq="Häufige Fragen",
  faq=[("Wird die Frist verschoben?", "Stand 28. Dezember 2026 haben wir keinen offiziellen Vorschlag für eine weitere Verschiebung gefunden. Die Kommission hat am 15. Dezember 2026 den Start ab dem 30. Dezember bestätigt. Am 4. Mai 2026 hat die Kommission die vorgesehene Überprüfung vorgelegt, ohne Änderungen am Text vorzuschlagen. Wir prüfen jede Woche auf Neuigkeiten."),
       ("Gibt es ein EUDR-Zertifikat?", "Nein. Ein offizielles Zertifikat gibt es nicht. Es zählen die Erklärung (Sorgfalts- oder vereinfachte Erklärung) und die Unterlagen dazu."),
       ("Was ist die Referenznummer?", "Wer im EU-System eine Erklärung einreicht, erhält eine Nummer. Wer direkt bei diesem Unternehmen kauft, bewahrt sie 5 Jahre auf, zusammen mit den Daten von Lieferanten und Kunden."),
       ("Was ist die vereinfachte Erklärung?", "Sie ist für Kleinst- und Kleinerzeuger in einem Land mit geringem Risiko, etwa in der EU, die verkaufen, was sie selbst erzeugen. Sie wird nur einmal eingereicht, mit Name, Anschrift, Erzeugnis und geschätzter Jahresmenge. Die Anschrift der Flächen genügt, keine Koordinaten."),
       ("Was passiert, wenn ich nichts tue?", "Die Sanktionen legt jeder EU-Staat fest: Bußgelder, deren Höchstbetrag mindestens 4 % des Jahresumsatzes in der EU erreichen muss, Einziehung von Ware und Einnahmen, vorübergehender Ausschluss von öffentlichen Aufträgen. In Deutschland tritt das Durchführungsgesetz vom 21. Dezember 2026 (BGBl. 2026 I Nr. 421) am 30. Dezember 2026 in Kraft. Für Einfuhr und Ausfuhr ist die Bundesanstalt für Landwirtschaft und Ernährung (BLE) zuständig.")],
  cta_h="Prüfen Sie Ihre Grundstücke kostenlos", cta_p="Satellitenprüfung auf Entwaldung nach 2020, ohne Konto und ohne Kosten. Wählen Sie Ihr Erzeugnis:",
  prod=("Kaffee", "Kakao", "Holz"),
  src_h="Quellen", note="Vereinfachte Übersicht, keine Rechtsberatung. Stand: 28. Dezember 2026."),
 "fr": dict(
  title="EUDR au 30 décembre 2026 : ce que vous devez faire (café, cacao, bois)",
  desc="Le RDUE s'applique à partir du 30 décembre 2026. Les dates, ce que doivent faire producteurs, acheteurs et importateurs de café, cacao et bois, et une vérification satellite gratuite.",
  meta="Guide · Mis à jour le 28 décembre 2026",
  h1="EUDR au 30 décembre 2026 : ce que vous devez faire",
  intro="À partir du 30 décembre 2026, le règlement européen sur la déforestation (EUDR ou RDUE) s'applique. Voici en bref ce qui change pour ceux qui produisent, achètent ou importent du café, du cacao et du bois.",
  h_dates="Les dates à retenir",
  dates=[("31 décembre 2020", "Date butoir : le produit ne doit pas venir de terres déboisées après ce jour. Vaut pour tous."),
         ("30 décembre 2026", "Début des obligations pour les moyennes et grandes entreprises, pour ceux qui achètent dans l'UE et revendent ou transforment, et pour le bois déjà soumis à l'ancien règlement bois de l'UE."),
         ("30 juin 2027", "Début des obligations pour les micro et petites entreprises qui produisent ou importent (si elles existaient déjà au 31 décembre 2024)."),
         ("30 décembre 2027", "Café soluble et autres produits ajoutés à la liste en 2026.")],
  h_faq="Questions fréquentes",
  faq=[("L'échéance sera-t-elle reportée ?", "Au 28 décembre 2026, nous n'avons trouvé aucune proposition officielle de nouveau report. Le 15 décembre 2026, la Commission a confirmé le démarrage au 30 décembre. Le 4 mai 2026, la Commission a présenté le réexamen prévu sans proposer de modifier le texte. Nous vérifions les nouveautés chaque semaine."),
       ("Existe-t-il un certificat EUDR ?", "Non. Il n'y a pas de certificat officiel. Ce qui compte, c'est la déclaration (de diligence raisonnée ou simplifiée) et les documents qui l'appuient."),
       ("Qu'est-ce que le numéro de référence ?", "Celui qui dépose une déclaration dans le système de l'UE reçoit un numéro. Celui qui achète directement à cette entreprise le conserve 5 ans, avec les données des fournisseurs et des clients."),
       ("Qu'est-ce que la déclaration simplifiée ?", "Elle concerne les micro et petits producteurs d'un pays à faible risque, comme ceux de l'UE, qui vendent ce qu'ils produisent. Elle se dépose une seule fois, avec nom, adresse, produit et quantité annuelle estimée. L'adresse des terres suffit, sans coordonnées."),
       ("Que se passe-t-il si je ne fais rien ?", "Chaque pays de l'UE fixe les sanctions : amendes dont le maximum doit atteindre au moins 4 % du chiffre d'affaires annuel dans l'UE, confiscation des marchandises et des recettes, exclusion temporaire des marchés publics.")],
  cta_h="Vérifiez gratuitement vos parcelles", cta_p="Vérification satellite de la déforestation après 2020, sans compte et sans frais. Choisissez votre produit :",
  prod=("Café", "Cacao", "Bois"),
  src_h="Sources", note="Résumé simplifié, pas un conseil juridique. Mis à jour le 28 décembre 2026."),
 "es": dict(
  title="EUDR desde el 30 de diciembre de 2026: qué tienes que hacer (café, cacao, madera)",
  desc="El EUDR se aplica desde el 30 de diciembre de 2026. Las fechas, qué deben hacer productores, compradores e importadores de café, cacao y madera, y una verificación satelital gratuita.",
  meta="Guía · Actualizada el 28 de diciembre de 2026",
  h1="EUDR desde el 30 de diciembre de 2026: qué tienes que hacer",
  intro="El 30 de diciembre de 2026 empieza a aplicarse el reglamento europeo sobre deforestación (EUDR). Aquí tienes, en breve, qué cambia para quien produce, compra o importa café, cacao y madera.",
  h_dates="Las fechas que debes recordar",
  dates=[("31 de diciembre de 2020", "Fecha límite: el producto no debe venir de tierras deforestadas después de este día. Vale para todos."),
         ("30 de diciembre de 2026", "Empiezan las obligaciones para las medianas y grandes empresas, para quien compra en la UE y revende o transforma, y para la madera ya sujeta al antiguo reglamento de la madera de la UE."),
         ("30 de junio de 2027", "Empiezan las obligaciones para las micro y pequeñas empresas que producen o importan (si ya existían el 31 de diciembre de 2024)."),
         ("30 de diciembre de 2027", "Café soluble y otros productos añadidos a la lista en 2026.")],
  h_faq="Preguntas frecuentes",
  faq=[("¿Se aplazará el plazo?", "A 28 de diciembre de 2026 no hemos encontrado ninguna propuesta oficial de un nuevo aplazamiento. El 15 de diciembre de 2026 la Comisión confirmó el inicio el 30 de diciembre. El 4 de mayo de 2026 la Comisión presentó la revisión prevista sin proponer cambios en el texto. Revisamos las novedades cada semana."),
       ("¿Existe un certificado EUDR?", "No. No hay un certificado oficial. Cuentan la declaración (de diligencia debida o simplificada) y los documentos que la respaldan."),
       ("¿Qué es el número de referencia?", "Quien presenta una declaración en el sistema de la UE recibe un número. Quien compra directamente a esa empresa lo conserva 5 años, junto con los datos de proveedores y clientes."),
       ("¿Qué es la declaración simplificada?", "Es para los micro y pequeños productores de un país de bajo riesgo, como los de la UE, que venden lo que producen. Se presenta una sola vez, con nombre, dirección, producto y cantidad anual estimada. Basta la dirección de las tierras, sin coordenadas."),
       ("¿Qué pasa si no hago nada?", "Cada país de la UE fija las sanciones: multas cuyo máximo debe llegar al menos al 4 % del volumen de negocios anual en la UE, decomiso de la mercancía y de los ingresos, exclusión temporal de la contratación pública.")],
  cta_h="Verifica gratis tus parcelas", cta_p="Verificación satelital de la deforestación después de 2020, sin cuenta y sin coste. Elige tu producto:",
  prod=("Café", "Cacao", "Madera"),
  src_h="Fuentes", note="Resumen simplificado, no es asesoramiento jurídico. Actualizada el 28 de diciembre de 2026."),
 "pl": dict(
  title="EUDR od 30 grudnia 2026 r.: co musisz zrobić (kawa, kakao, drewno)",
  desc="EUDR obowiązuje od 30 grudnia 2026 r. Daty, obowiązki producentów, kupujących i importerów kawy, kakao i drewna oraz bezpłatna weryfikacja satelitarna.",
  meta="Przewodnik · Aktualizacja: 28 grudnia 2026 r.",
  h1="EUDR od 30 grudnia 2026 r.: co musisz zrobić",
  intro="Od 30 grudnia 2026 r. zaczyna obowiązywać unijne rozporządzenie w sprawie wylesiania (EUDR). Oto w skrócie, co zmienia się dla tych, którzy produkują, kupują lub importują kawę, kakao i drewno.",
  h_dates="Daty, które warto zapamiętać",
  dates=[("31 grudnia 2020 r.", "Data graniczna: produkt nie może pochodzić z gruntów wylesionych po tym dniu. Dotyczy wszystkich."),
         ("30 grudnia 2026 r.", "Obowiązki zaczynają się dla średnich i dużych firm, dla kupujących w UE, którzy odsprzedają lub przetwarzają, oraz dla drewna objętego dawnym unijnym rozporządzeniem w sprawie drewna."),
         ("30 czerwca 2027 r.", "Obowiązki zaczynają się dla mikro- i małych firm, które produkują lub importują (jeśli istniały już 31 grudnia 2024 r.)."),
         ("30 grudnia 2027 r.", "Kawa rozpuszczalna i inne produkty dodane do wykazu w 2026 r.")],
  h_faq="Najczęstsze pytania",
  faq=[("Czy termin zostanie przesunięty?", "Na 28 grudnia 2026 r. nie znaleźliśmy żadnej oficjalnej propozycji ponownego przesunięcia. 15 grudnia 2026 r. Komisja potwierdziła rozpoczęcie stosowania od 30 grudnia. 4 maja 2026 r. Komisja przedstawiła przewidziany przegląd bez propozycji zmian w tekście. Sprawdzamy nowości co tydzień."),
       ("Czy istnieje certyfikat EUDR?", "Nie. Nie ma oficjalnego certyfikatu. Liczy się oświadczenie (o należytej staranności lub uproszczone) i dokumenty, które je potwierdzają."),
       ("Co to jest numer referencyjny?", "Kto składa oświadczenie w systemie UE, otrzymuje numer. Kto kupuje bezpośrednio od tej firmy, przechowuje go przez 5 lat wraz z danymi dostawców i klientów."),
       ("Co to jest uproszczone oświadczenie?", "Jest dla mikro- i małych producentów z kraju niskiego ryzyka, np. z UE, którzy sprzedają to, co sami produkują. Składa się je tylko raz, z nazwą, adresem, produktem i szacowaną roczną ilością. Wystarczy adres gruntów, bez współrzędnych."),
       ("Co jeśli nic nie zrobię?", "Kary ustala każde państwo UE: grzywny, których maksimum musi wynosić co najmniej 4% rocznego obrotu w UE, konfiskata towarów i przychodów, czasowe wykluczenie z zamówień publicznych.")],
  cta_h="Sprawdź bezpłatnie swoje działki", cta_p="Satelitarna kontrola wylesiania po 2020 r., bez konta i bez kosztów. Wybierz produkt:",
  prod=("Kawa", "Kakao", "Drewno"),
  src_h="Źródła", note="Uproszczone podsumowanie, nie porada prawna. Aktualizacja: 28 grudnia 2026 r."),
}

SOURCES = [("https://eur-lex.europa.eu/eli/reg/2023/1115/oj", "Regulation (EU) 2023/1115 (EUDR)"),
           ("https://eur-lex.europa.eu/eli/reg/2025/2650/oj", "Regulation (EU) 2025/2650 (amendment)"),
           ("https://environment.ec.europa.eu/topics/forests/deforestation/regulation-deforestation-free-products_en", "European Commission: Regulation on deforestation-free products"),
           ("https://environment.ec.europa.eu/news/groundbreaking-eu-deforestation-law-apply-end-year-2026-12-15_en", "European Commission, 15 December 2026: the EUDR applies from the end of the year"),
           ("https://www.recht.bund.de/eli/bund/bgbl-1/2026/421", "BGBl. 2026 I Nr. 421: Gesetz zur Neuregelung des Rechts über entwaldungsfreie Produkte (Germany)")]

STYLE = """<style>
.guide{max-width:760px}
.guide h1{font-family:"Bricolage Grotesque",system-ui,-apple-system,"Segoe UI",sans-serif;font-weight:720;font-size:clamp(1.9rem,4.5vw,2.6rem);line-height:1.08;letter-spacing:-.02em;margin:.4rem 0 .8rem}
.guide h2{font-family:"Bricolage Grotesque",system-ui,-apple-system,"Segoe UI",sans-serif;font-weight:900;font-size:1.4rem;margin:2.2rem 0 .7rem}
.guide p{line-height:1.6}
.guide .meta{font-family:"Bricolage Grotesque",system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.8rem;color:var(--ink-faint)}
.guide .intro{font-size:1.12rem;line-height:1.55}
.dates{list-style:none;padding:0;margin:0;display:grid;gap:.6rem}
.dates li{display:grid;grid-template-columns:11rem 1fr;gap:1rem;align-items:baseline;border-bottom:1px solid var(--line);padding:.5rem 0;line-height:1.5}
.dates b{font-family:"Bricolage Grotesque",system-ui,sans-serif;font-variant-numeric:tabular-nums}
.dates li.now b{color:var(--accent)}
@media (max-width:600px){.dates li{grid-template-columns:1fr;gap:.1rem}}
.guide details{border-bottom:1px solid var(--line);padding:.7rem 0}.guide summary{cursor:pointer;font-weight:600}
.guide details p{margin:.5rem 0 0}
.guide .cta{background:var(--accent-soft);border-radius:14px;padding:1.2rem;margin:2.4rem 0}
.guide .cta h2{margin-top:0}
.guide .cta .btns{display:flex;gap:.6rem;flex-wrap:wrap}
.guide .src{font-size:.85rem}.guide .note{font-size:.82rem;color:var(--ink-faint)}
.guide .roles{margin:0}
""" + inject_roles.CSS + "</style>"


def page(l):
    t = T[l]
    url = GUIDE[l]
    alts = "\n".join('<link rel="alternate" hreflang="%s" href="https://eudrzy.com%s">' % (x, GUIDE[x]) for x in GUIDE)
    alts += '\n<link rel="alternate" hreflang="x-default" href="https://eudrzy.com%s">' % GUIDE["en"]
    langs = " · ".join('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (GUIDE[x], x, x, NAMES[x]) for x in GUIDE if x != l)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    art_ld = {"@context": "https://schema.org", "@type": "Article", "headline": t["h1"], "inLanguage": l,
              "dateModified": "2026-12-28", "author": {"@type": "Organization", "name": "EUDRzy", "url": "https://eudrzy.com/method.html"},
              "publisher": {"@type": "Organization", "name": "EUDRzy"}}
    dates = "".join('<li%s><b>%s</b><span>%s</span></li>' % (' class="now"' if i == 1 else "", E(d), E(x)) for i, (d, x) in enumerate(t["dates"]))
    faq = "".join("<details><summary>%s</summary><p>%s</p></details>" % (E(q), E(a)) for q, a in t["faq"])
    roles = inject_roles.block(l).replace('href="#qc"', 'href="%s#qc"' % HOME[l])
    roles = re.sub(r'<p class="fine"><a href="[^"]*" data-t="guide_link">.*?</a></p>', "", roles)
    roles = roles.replace('<h3 class="rh"', '<h2 class="rh"').replace("</h3>", "</h2>", 1)
    btns = "".join('<a class="btn" href="%s#tool">%s</a>' % (PAGES[l][k], E(n)) for k, n in zip(("coffee", "cocoa", "wood"), t["prod"]))
    src = "".join('<li><a href="%s" rel="noopener">%s</a></li>' % (u, E(n)) for u, n in SOURCES)
    a = "/assets/"
    return f"""<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<title>{E(t["title"])} | EUDRzy</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{E(t["desc"])}">
<link rel="canonical" href="https://eudrzy.com{url}">
{alts}
<link rel="icon" href="{a}favicon.svg?v=2" type="image/svg+xml">
<link rel="apple-touch-icon" href="{a}apple-touch-icon.png?v=2">
<meta name="theme-color" content="#2E7D52">
<meta property="og:type" content="article">
<meta property="og:site_name" content="EUDRzy">
<meta property="og:title" content="{E(t["h1"])}">
<meta property="og:description" content="{E(t["desc"])}">
<meta property="og:url" content="https://eudrzy.com{url}">
<meta property="og:image" content="https://eudrzy.com/assets/og-eudrzy.jpg">
<meta property="og:locale" content="{LOC[l]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{a}fonts/fonts.css">
<link rel="stylesheet" href="{a}gp.css?v=20261213">
<script>window.GP_LANG_URLS={json.dumps(GUIDE)};</script>
<script src="{a}gp.js?v=20261212"></script>
{STYLE}
<script type="application/ld+json">{json.dumps(art_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
</head>
<body>
<nav class="top" id="gpnav"></nav>
<main class="wrap guide" style="padding-top:2rem">
<div class="meta">{E(t["meta"])} · {langs}</div>
<h1>{E(t["h1"])}</h1>
<p class="intro">{E(t["intro"])}</p>
<h2>{E(t["h_dates"])}</h2>
<ul class="dates">{dates}</ul>
<div style="margin-top:2.2rem">{roles}</div>
<h2>{E(t["h_faq"])}</h2>
{faq}
<div class="cta"><h2>{E(t["cta_h"])}</h2><p>{E(t["cta_p"])}</p><div class="btns">{btns}</div></div>
<h2>{E(t["src_h"])}</h2>
<ul class="src">{src}</ul>
<p class="note">{E(t["note"])}</p>
</main>
<footer class="ft" id="gpfoot"></footer>
<script>GP.lang="{l}";GP.nav();</script>
</body>
</html>
"""


def main():
    for l in T:
        p = os.path.join(ROOT, GUIDE[l].lstrip("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(page(l))
        print("ok", GUIDE[l])


if __name__ == "__main__":
    main()
