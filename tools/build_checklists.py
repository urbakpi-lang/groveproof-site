"""Checklist EUDR per torrefazioni in tutte le lingue del sito.

Modello: eudr-checklist.html (inglese). Genera /it/, /fr/, /es/, /pl/eudr-checklist.html con i testi qui sotto,
e aggiorna in tutte e 6 le versioni (compresa la tedesca eudr-checkliste.html) i collegamenti tra le lingue
(hreflang, riga «altre lingue», selettore di lingua del menu tramite window.GP_LANG_URLS).
Uso: python3 tools/build_checklists.py   (dalla cartella del sito)
"""
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
URLS = {"en": "/eudr-checklist.html", "de": "/eudr-checkliste.html", "it": "/it/eudr-checklist.html",
        "fr": "/fr/eudr-checklist.html", "es": "/es/eudr-checklist.html", "pl": "/pl/eudr-checklist.html"}
NAMES = {"en": "English", "de": "Deutsch", "it": "Italiano", "fr": "Français", "es": "Español", "pl": "Polski"}
FILES = {"en": "eudr-checklist.html", "de": "eudr-checkliste.html", "it": "it/eudr-checklist.html",
         "fr": "fr/eudr-checklist.html", "es": "es/eudr-checklist.html", "pl": "pl/eudr-checklist.html"}

T = {
 "it": dict(
  title="Checklist EUDR per torrefazioni", desc="Checklist EUDR interattiva per torrefazioni: trova il tuo ruolo, spunta i passi, conserva in digitale i numeri di riferimento. Gratis, senza account.",
  meta="Checklist · Aggiornata il 2 dicembre 2026",
  intro="Si applica dal 30 dicembre 2026 (grandi e medie imprese, e torrefazioni che comprano da un importatore UE) e dal 30 giugno 2027 (micro e piccole imprese che importano direttamente, se costituite entro il 31/12/2024). Data limite per la deforestazione: 31 dicembre 2020. I tuoi progressi restano salvati solo in questo browser.",
  h_role="1. Il tuo ruolo", q_role="Come compri il caffè verde? Se usi più canali, scegli il più impegnativo.",
  r_op="Direttamente all'origine – lo porto io nell'UE", r_op_s="Sei un <b>operatore</b>: geolocalizzazione di ogni appezzamento, valutazione del rischio e dichiarazione di dovuta diligenza nel sistema informativo UE prima dell'importazione.",
  r_ds="Da un importatore nell'UE", r_ds_s="Sei il <b>primo operatore a valle</b>: nessuna dichiarazione tua. Raccogli e conservi il numero di riferimento della dichiarazione di dovuta diligenza del tuo importatore.",
  r_tr="Da un commerciante o da un'altra torrefazione", r_tr_s="Sei <b>più a valle</b>: conservi le informazioni sui tuoi partner commerciali diretti.",
  h_tick="2. Spunta",
  items=["Definisci il ruolo per ogni fornitore (importazione diretta o importatore UE).",
         "Concorda con ogni importatore che il numero di riferimento della dichiarazione arrivi con ogni consegna.",
         "Archivia i numeri di riferimento per lotto.",
         "Chiedi ai produttori la geolocalizzazione di ogni appezzamento (punto o poligono).",
         "Fai la valutazione del rischio e presenta la dichiarazione di dovuta diligenza prima dell'importazione.",
         "Controlla gli appezzamenti con i dati satellitari: perdita di foresta dopo il 31 dicembre 2020?",
         "Tieni un elenco di clienti e fornitori.",
         "Conserva tutto per almeno cinque anni.",
         "Grandi imprese (non PMI): verifica la registrazione nel sistema informativo UE."],
  done="{n} di {t} fatti",
  h_keep="3. Conserva in digitale i numeri di riferimento",
  keep="L'account gratuito EUDRzy ha il registro: fornitore, lotto, numero di riferimento, appezzamenti – con verifica satellitare ed esportazione in CSV o PDF.",
  btn="Crea il tuo registro gratuito", check="Verifica un appezzamento →", print="Stampa", pdf="Versione PDF (in inglese)",
  reset="Azzera", guide="Leggi la guida completa (in inglese) →", note="Non è una consulenza legale. Fonti e spiegazioni nella guida."),
 "fr": dict(
  title="Checklist EUDR pour torréfacteurs", desc="Checklist EUDR interactive pour torréfacteurs : trouvez votre rôle, cochez les étapes, conservez les numéros de référence en numérique. Gratuit, sans compte.",
  meta="Checklist · Mise à jour le 2 décembre 2026",
  intro="S'applique à partir du 30 décembre 2026 (grandes et moyennes entreprises, et torréfacteurs qui achètent à un importateur de l'UE) et à partir du 30 juin 2027 (micro et petites entreprises qui importent elles-mêmes, si créées au plus tard le 31/12/2024). Date limite de déforestation : 31 décembre 2020. Votre progression est enregistrée uniquement dans ce navigateur.",
  h_role="1. Votre rôle", q_role="Comment achetez-vous votre café vert ? Si vous passez par plusieurs voies, choisissez la plus exigeante.",
  r_op="Directement à l'origine – je l'importe moi-même dans l'UE", r_op_s="Vous êtes un <b>opérateur</b> : géolocalisation de chaque parcelle, évaluation des risques et déclaration de diligence raisonnée dans le système d'information de l'UE avant l'importation.",
  r_ds="Auprès d'un importateur de l'UE", r_ds_s="Vous êtes le <b>premier opérateur en aval</b> : pas de déclaration propre. Vous recueillez et conservez le numéro de référence de la déclaration de diligence raisonnée de votre importateur.",
  r_tr="Auprès d'un négociant ou d'un autre torréfacteur", r_tr_s="Vous êtes <b>plus en aval</b> : vous conservez les informations sur vos partenaires commerciaux directs.",
  h_tick="2. À cocher",
  items=["Définir le rôle pour chaque fournisseur (importation directe ou importateur de l'UE).",
         "Convenir avec chaque importateur que le numéro de référence de la déclaration accompagne chaque livraison.",
         "Classer les numéros de référence par lot.",
         "Demander aux producteurs la géolocalisation de chaque parcelle (point ou polygone).",
         "Réaliser l'évaluation des risques et soumettre la déclaration de diligence raisonnée avant l'importation.",
         "Vérifier les parcelles avec des données satellite : perte de forêt après le 31 décembre 2020 ?",
         "Tenir une liste des clients et des fournisseurs.",
         "Tout conserver au moins cinq ans.",
         "Grandes entreprises (hors PME) : vérifier l'enregistrement dans le système d'information de l'UE."],
  done="{n} sur {t} faits",
  h_keep="3. Conserver les numéros de référence en numérique",
  keep="Le compte gratuit EUDRzy comprend le registre : fournisseur, lot, numéro de référence, parcelles – avec vérification satellite et export en CSV ou PDF.",
  btn="Créer votre registre gratuit", check="Vérifier une parcelle →", print="Imprimer", pdf="Version PDF (en anglais)",
  reset="Réinitialiser", guide="Lire le guide complet (en anglais) →", note="Ceci n'est pas un conseil juridique. Sources et explications dans le guide."),
 "es": dict(
  title="Checklist EUDR para tostadores", desc="Checklist EUDR interactiva para tostadores: encuentre su rol, marque los pasos y guarde en digital los números de referencia. Gratis, sin cuenta.",
  meta="Checklist · Actualizada el 2 de diciembre de 2026",
  intro="Se aplica desde el 30 de diciembre de 2026 (grandes y medianas empresas, y tostadores que compran a un importador de la UE) y desde el 30 de junio de 2027 (micro y pequeñas empresas que importan directamente, si se constituyeron a más tardar el 31/12/2024). Fecha límite de deforestación: 31 de diciembre de 2020. Su progreso se guarda solo en este navegador.",
  h_role="1. Su rol", q_role="¿Cómo compra su café verde? Si usa varias vías, elija la más exigente.",
  r_op="Directamente en origen – lo introduzco yo en la UE", r_op_s="Usted es un <b>operador</b>: geolocalización de cada parcela, evaluación de riesgos y declaración de diligencia debida en el sistema de información de la UE antes de importar.",
  r_ds="A un importador de la UE", r_ds_s="Usted es el <b>primer operador posterior</b>: no presenta declaración propia. Recoge y conserva el número de referencia de la declaración de diligencia debida de su importador.",
  r_tr="A un comerciante o a otro tostador", r_tr_s="Usted está <b>más abajo en la cadena</b>: conserva la información sobre sus socios comerciales directos.",
  h_tick="2. Marque",
  items=["Defina el rol de cada proveedor (importación directa o importador de la UE).",
         "Acuerde con cada importador que el número de referencia de la declaración acompañe cada entrega.",
         "Archive los números de referencia por lote.",
         "Pida a los productores la geolocalización de cada parcela (punto o polígono).",
         "Haga la evaluación de riesgos y presente la declaración de diligencia debida antes de importar.",
         "Compruebe las parcelas con datos satelitales: ¿pérdida de bosque después del 31 de diciembre de 2020?",
         "Lleve una lista de clientes y proveedores.",
         "Conserve todo al menos cinco años.",
         "Grandes empresas (no pymes): compruebe el registro en el sistema de información de la UE."],
  done="{n} de {t} hechos",
  h_keep="3. Guarde en digital los números de referencia",
  keep="La cuenta gratuita de EUDRzy incluye el registro: proveedor, lote, número de referencia, parcelas – con verificación satelital y exportación en CSV o PDF.",
  btn="Cree su registro gratuito", check="Verificar una parcela →", print="Imprimir", pdf="Versión PDF (en inglés)",
  reset="Reiniciar", guide="Leer la guía completa (en inglés) →", note="No es asesoramiento jurídico. Fuentes y explicaciones en la guía."),
 "pl": dict(
  title="Lista kontrolna EUDR dla palarni kawy", desc="Interaktywna lista kontrolna EUDR dla palarni: ustal swoją rolę, odhaczaj kroki, przechowuj numery referencyjne w formie cyfrowej. Bezpłatnie, bez konta.",
  meta="Lista kontrolna · Aktualizacja: 2 grudnia 2026",
  intro="Obowiązuje od 30 grudnia 2026 r. (duże i średnie przedsiębiorstwa oraz palarnie kupujące od importera z UE) i od 30 czerwca 2027 r. (mikro i małe przedsiębiorstwa, które same importują, jeśli powstały do 31.12.2024). Data graniczna wylesiania: 31 grudnia 2020 r. Postęp zapisuje się tylko w tej przeglądarce.",
  h_role="1. Twoja rola", q_role="Jak kupujesz zieloną kawę? Jeśli korzystasz z kilku dróg, wybierz najbardziej wymagającą.",
  r_op="Bezpośrednio u źródła – sam wprowadzam ją do UE", r_op_s="Jesteś <b>podmiotem</b>: geolokalizacja każdej działki, ocena ryzyka i oświadczenie o należytej staranności w systemie informacyjnym UE przed importem.",
  r_ds="Od importera w UE", r_ds_s="Jesteś <b>pierwszym podmiotem niższego szczebla</b>: nie składasz własnego oświadczenia. Zbierasz i przechowujesz numer referencyjny oświadczenia o należytej staranności swojego importera.",
  r_tr="Od handlowca lub innej palarni", r_tr_s="Jesteś <b>dalej w łańcuchu</b>: przechowujesz informacje o swoich bezpośrednich partnerach handlowych.",
  h_tick="2. Odhacz",
  items=["Ustal rolę każdego dostawcy (import bezpośredni lub importer z UE).",
         "Uzgodnij z każdym importerem, że numer referencyjny oświadczenia trafia do Ciebie z każdą dostawą.",
         "Przechowuj numery referencyjne według partii.",
         "Poproś producentów o geolokalizację każdej działki (punkt lub wielokąt).",
         "Przeprowadź ocenę ryzyka i złóż oświadczenie o należytej staranności przed importem.",
         "Sprawdź działki danymi satelitarnymi: utrata lasu po 31 grudnia 2020 r.?",
         "Prowadź listę klientów i dostawców.",
         "Przechowuj wszystko co najmniej pięć lat.",
         "Duże przedsiębiorstwa (nie MŚP): sprawdź rejestrację w systemie informacyjnym UE."],
  done="Zrobione: {n} z {t}",
  h_keep="3. Przechowuj numery referencyjne cyfrowo",
  keep="Bezpłatne konto EUDRzy ma rejestr: dostawca, partia, numer referencyjny, działki – z weryfikacją satelitarną i eksportem do CSV lub PDF.",
  btn="Załóż bezpłatny rejestr", check="Sprawdź działkę →", print="Drukuj", pdf="Wersja PDF (po angielsku)",
  reset="Wyczyść", guide="Przeczytaj pełny przewodnik (po angielsku) →", note="To nie jest porada prawna. Źródła i wyjaśnienia w przewodniku."),
}


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;")


def langlinks(cur):
    return " · ".join('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (URLS[l], l, l, NAMES[l]) for l in URLS if l != cur)


def head_links():
    out = ['<link rel="alternate" hreflang="%s" href="https://eudrzy.com%s">' % (l, URLS[l]) for l in URLS]
    out.append('<link rel="alternate" hreflang="x-default" href="https://eudrzy.com%s">' % URLS["en"])
    return "\n".join(out)


def common(s, lang):
    """hreflang, riga delle lingue e mappa per il selettore di lingua: uguali in tutte le versioni."""
    s = re.sub(r'(<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n)+', head_links() + "\n", s, count=1)
    s = re.sub(r'(<div class="meta">[^<]*·) .*?</div>', lambda m: m.group(1) + " " + langlinks(lang) + "</div>", s, count=1)
    mp = "<script>window.GP_LANG_URLS=%s;</script>\n" % str(URLS).replace("'", '"')
    s = re.sub(r'<script>window\.GP_LANG_URLS=.*?</script>\n', "", s)
    s = s.replace('<script src="', mp + '<script src="', 1) if "GP_LANG_URLS" not in s else s
    return s


def build(lang, src):
    t = T[lang]
    s = src.replace('<html lang="en">', '<html lang="%s">' % lang, 1)
    # percorsi assoluti: la pagina sta in /<lang>/
    s = re.sub(r'(href|src)="(assets/[^"]+)"', r'\1="/\2"', s)
    s = s.replace('<title>EUDR checklist for coffee roasters — EUDRzy</title>', "<title>%s — EUDRzy</title>" % t["title"])
    s = s.replace('content="Interactive EUDR checklist for coffee roasters: find your role, tick off the steps, keep reference numbers digitally. Free, no account."', 'content="%s"' % esc(t["desc"]))
    s = s.replace('<meta property="og:title" content="EUDR checklist for coffee roasters">', '<meta property="og:title" content="%s">' % esc(t["title"]))
    s = s.replace('<link rel="canonical" href="https://eudrzy.com/eudr-checklist.html">', '<link rel="canonical" href="https://eudrzy.com%s">' % URLS[lang])
    s = re.sub(r'<div class="meta">Checklist · Updated 2 December 2026 ·', '<div class="meta">%s ·' % t["meta"], s)
    s = s.replace("<h1>EUDR checklist for coffee roasters</h1>", "<h1>%s</h1>" % t["title"])
    s = re.sub(r'<p class="intro">.*?</p>', '<p class="intro">%s</p>' % t["intro"], s, count=1)
    s = s.replace("<h2>1. Your role</h2><p>How do you buy your green coffee? If you use several routes, pick the strictest.</p>",
                  "<h2>%s</h2><p>%s</p>" % (t["h_role"], t["q_role"]))
    for k in ("op", "ds", "tr"):
        s = re.sub(r'(<input type="radio" name="role" value="%s"><span><b>).*?(</b><small>).*?(</small>)' % k,
                   lambda m, k=k: m.group(1) + t["r_" + k] + m.group(2) + t["r_" + k + "_s"] + m.group(3), s, count=1)
    s = s.replace("<h2>2. Tick off</h2>", "<h2>%s</h2>" % t["h_tick"])
    for i, txt in enumerate(t["items"]):
        s = re.sub(r'(<input type="checkbox" data-i="%d"><span>).*?(</span>)' % i, lambda m, txt=txt: m.group(1) + txt + m.group(2), s, count=1)
    s = s.replace('var DONE="{n} of {t} done"', 'var DONE="%s"' % t["done"])
    s = s.replace("<h2>3. Keep reference numbers digitally</h2>", "<h2>%s</h2>" % t["h_keep"])
    s = re.sub(r'(<div class="box2"><p style="margin-top:0">).*?(</p>)', lambda m: m.group(1) + t["keep"] + m.group(2), s, count=1)
    s = s.replace('<a class="btn" href="app.html?utm_source=checklist&amp;utm_campaign=en">Create your free register</a>',
                  '<a class="btn" href="/app.html?utm_source=checklist&amp;utm_campaign=%s">%s</a>' % (lang, t["btn"]))
    s = s.replace('<a href="coffee.html?utm_source=checklist&amp;utm_campaign=en#tool">Check a plot →</a>',
                  '<a href="/%s/coffee.html?utm_source=checklist&amp;utm_campaign=%s#tool">%s</a>' % (lang, lang, t["check"]))
    s = s.replace('<button onclick="window.print()">Print</button><a href="/assets/eudr-checklist-roasters.pdf">PDF version</a><button id="reset">Reset</button><a href="eudr-coffee-roasters.html">Read the full guide →</a>',
                  '<button onclick="window.print()">%s</button><a href="/assets/eudr-checklist-roasters.pdf">%s</a><button id="reset">%s</button><a href="/eudr-coffee-roasters.html">%s</a>'
                  % (t["print"], t["pdf"], t["reset"], t["guide"]))
    s = re.sub(r'(<p class="note"[^>]*>).*?(</p>)', lambda m: m.group(1) + t["note"] + m.group(2), s, count=1)
    s = s.replace('GP.lang="en";GP.nav();', 'GP.lang="%s";GP.nav();' % lang)
    leftover = [w for w in ("Tick off", "Your role", "Print</button>", "Reset</button>", "Create your free register", "Applies from") if w in s]
    assert not leftover, (lang, leftover)
    return common(s, lang)


def main():
    src = open(os.path.join(ROOT, FILES["en"]), encoding="utf-8").read()
    for lang in T:
        p = os.path.join(ROOT, FILES[lang])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(build(lang, src))
        print("ok", FILES[lang])
    for lang in ("en", "de"):
        p = os.path.join(ROOT, FILES[lang])
        s = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(common(s, lang))
        print("aggiornato", FILES[lang])


if __name__ == "__main__":
    main()
