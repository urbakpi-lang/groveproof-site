"""Chi c'è dietro EUDRzy e cosa succede ai dati (12/12/2026). Idempotente: python3 tools/trust_texts.py

1. «Chi siamo» (method.html in 6 lingue): progetto indipendente e gratuito, senza nome della persona
   (il nome resta solo nelle note legali, dove lo richiede il § 5 DDG).
2. Note legali: Partita IVA → nessuna, progetto privato non commerciale (anche in tools/legal_pages.py).
3. Piè di pagina: «Chi siamo» ed email in gp.js e nelle pagine caffè/cacao/legno.
4. Riga sui dati accanto alla verifica (home #qc e pagine caffè/cacao/legno #tool). Fatti presi dalla privacy:
   server e database a Francoforte; a Global Forest Watch (WRI) va solo la forma dell'appezzamento, senza nomi né email.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("en", "de", "it", "fr", "es", "pl")
PRE = {l: "" if l == "en" else l + "/" for l in LANGS}

P = {
 "en": "EUDRzy is an independent, free tool that helps anyone who produces, buys or imports coffee, cocoa or wood with the EU Deforestation Regulation (EUDR). This page explains who is behind it, which data we use, how a verdict is reached and where its limits are.",
 "de": "EUDRzy ist ein unabhängiges, kostenloses Werkzeug für alle, die Kaffee, Kakao oder Holz erzeugen, kaufen oder einführen und die EU-Entwaldungsverordnung (EUDR) erfüllen müssen. Hier steht, wer dahintersteht, welche Daten wir nutzen, wie ein Ergebnis zustande kommt und wo seine Grenzen liegen.",
 "it": "EUDRzy è uno strumento indipendente e gratuito che aiuta chi produce, compra o importa caffè, cacao o legno con il Regolamento UE sulla deforestazione (EUDR). Qui spieghiamo chi c'è dietro, quali dati usiamo, come si arriva a un esito e quali sono i suoi limiti.",
 "fr": "EUDRzy est un outil indépendant et gratuit qui aide ceux qui produisent, achètent ou importent du café, du cacao ou du bois face au règlement européen sur la déforestation (EUDR). Cette page explique qui est derrière, quelles données nous utilisons, comment un résultat est obtenu et quelles sont ses limites.",
 "es": "EUDRzy es una herramienta independiente y gratuita que ayuda a quien produce, compra o importa café, cacao o madera con el Reglamento de la UE sobre deforestación (EUDR). Aquí explicamos quién está detrás, qué datos usamos, cómo se llega a un resultado y cuáles son sus límites.",
 "pl": "EUDRzy to niezależne, bezpłatne narzędzie dla tych, którzy produkują, kupują lub importują kawę, kakao lub drewno i muszą stosować unijne rozporządzenie w sprawie wylesiania (EUDR). Wyjaśniamy tu, kto za nim stoi, jakich danych używamy, jak powstaje wynik i jakie ma ograniczenia.",
}
IMP = {"en": "legal notice", "de": "Impressum", "it": "note legali", "fr": "mentions légales", "es": "aviso legal", "pl": "nocie prawnej"}
WHO = {
 "en": "EUDRzy is an independent, non-commercial project based in Berlin. It is not a company: it sells nothing, shows no advertising and does not sell data. It was created to help small producers, roasters, chocolate makers and the wood trade understand the EUDR and check their plots at no cost, using public satellite data explained below. Questions or corrections: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>. The provider details required by law are in the <a href=\"/impressum.html\">legal notice</a>.",
 "de": "EUDRzy ist ein unabhängiges, nicht kommerzielles Projekt aus Berlin. Es ist kein Unternehmen: Es verkauft nichts, zeigt keine Werbung und verkauft keine Daten. Es soll kleinen Erzeugern, Röstereien, Chocolatiers und dem Holzhandel helfen, die EUDR zu verstehen und ihre Flächen kostenlos zu prüfen, mit öffentlichen Satellitendaten, die unten erklärt sind. Fragen oder Korrekturen: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>. Die gesetzlich vorgeschriebenen Anbieterangaben stehen im <a href=\"/impressum.html\">Impressum</a>.",
 "it": "EUDRzy è un progetto indipendente e non commerciale, con sede a Berlino. Non è un'azienda: non vende nulla, non mostra pubblicità e non vende dati. È nato per aiutare piccoli produttori, torrefazioni, cioccolatieri e chi lavora il legno a capire l'EUDR e a verificare i propri terreni senza costi, con dati satellitari pubblici spiegati qui sotto. Domande o correzioni: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>. I dati del gestore richiesti dalla legge sono nelle <a href=\"/impressum.html\">note legali</a>.",
 "fr": "EUDRzy est un projet indépendant et non commercial, basé à Berlin. Ce n'est pas une entreprise : il ne vend rien, n'affiche pas de publicité et ne vend pas de données. Il a été créé pour aider les petits producteurs, torréfacteurs, chocolatiers et professionnels du bois à comprendre l'EUDR et à vérifier leurs parcelles gratuitement, avec des données satellitaires publiques expliquées ci-dessous. Questions ou corrections : <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>. Les informations légales sur le prestataire figurent dans les <a href=\"/impressum.html\">mentions légales</a>.",
 "es": "EUDRzy es un proyecto independiente y sin fines comerciales, con sede en Berlín. No es una empresa: no vende nada, no muestra publicidad y no vende datos. Nació para ayudar a pequeños productores, tostadores, chocolateros y al sector de la madera a entender el EUDR y verificar sus parcelas sin coste, con datos satelitales públicos explicados más abajo. Preguntas o correcciones: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>. Los datos del prestador exigidos por la ley están en el <a href=\"/impressum.html\">aviso legal</a>.",
 "pl": "EUDRzy to niezależny, niekomercyjny projekt z siedzibą w Berlinie. Nie jest firmą: nic nie sprzedaje, nie wyświetla reklam i nie sprzedaje danych. Powstał, by pomóc małym producentom, palarniom, czekoladziarniom i branży drzewnej zrozumieć EUDR i bezpłatnie sprawdzić swoje działki, korzystając z publicznych danych satelitarnych opisanych poniżej. Pytania lub poprawki: <a href=\"mailto:info@eudrzy.com\">info@eudrzy.com</a>. Wymagane prawem dane usługodawcy znajdują się w <a href=\"/impressum.html\">nocie prawnej</a>.",
}
VAT_OLD = {"en": "Not yet assigned.", "de": "Noch nicht zugeteilt.", "it": "Non ancora assegnata.", "fr": "Pas encore attribué.",
           "es": "Aún no asignado.", "pl": "Jeszcze nie nadany."}
VAT_NEW = {"en": "None: private, non-commercial project.", "de": "Keine: privates, nicht kommerzielles Projekt.",
           "it": "Nessuna: progetto privato non commerciale.", "fr": "Aucun : projet privé non commercial.",
           "es": "Ninguno: proyecto privado sin fines comerciales.", "pl": "Brak: prywatny projekt niekomercyjny."}
ABOUT = {"en": "About us", "de": "Über uns", "it": "Chi siamo", "fr": "Qui sommes-nous", "es": "Quiénes somos", "pl": "O nas"}
TRUST = {
 "en": "Your data stay on servers in the EU (Frankfurt) and are never sold. Only the shape of your plots, without names or emails, goes to the satellite service. You can ask for deletion at any time.",
 "de": "Ihre Daten bleiben auf Servern in der EU (Frankfurt) und werden nie verkauft. Nur die Form Ihrer Flächen, ohne Namen oder E-Mail, geht an den Satellitendienst. Sie können jederzeit die Löschung verlangen.",
 "it": "I tuoi dati restano su server nell'UE (Francoforte) e non vengono mai venduti. Al servizio satellitare va solo la forma dei terreni, senza nomi né email. Puoi chiederne la cancellazione quando vuoi.",
 "fr": "Vos données restent sur des serveurs dans l'UE (Francfort) et ne sont jamais vendues. Seule la forme de vos parcelles, sans nom ni e-mail, est envoyée au service satellite. Vous pouvez demander leur suppression à tout moment.",
 "es": "Tus datos se quedan en servidores de la UE (Fráncfort) y nunca se venden. Al servicio satelital solo llega la forma de tus parcelas, sin nombres ni correos. Puedes pedir que se borren cuando quieras.",
 "pl": "Twoje dane pozostają na serwerach w UE (Frankfurt) i nigdy nie są sprzedawane. Do usługi satelitarnej trafia tylko kształt działek, bez nazwisk i e-maili. W każdej chwili możesz poprosić o ich usunięcie.",
}
PRIV = {"en": "Privacy", "de": "Datenschutz", "it": "Privacy", "fr": "Confidentialité", "es": "Privacidad", "pl": "Prywatność"}
CSS = ".trust{font-size:.9rem;color:var(--ink-soft,#4a5a50);margin:.8rem 0 0;line-height:1.5}"


def rd(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def wr(p, t): open(os.path.join(ROOT, p), "w", encoding="utf-8").write(t)
def trust_p(l): return '<p class="trust" data-trust>%s <a href="/privacy.html">%s</a></p>' % (TRUST[l], PRIV[l])


def method():
    for l in LANGS:
        f = PRE[l] + "method.html"; t = rd(f)
        m = re.search(r"GP\.strings = (\{.*?\});\n", t)
        d = json.loads(m.group(1))
        for x in LANGS:
            d[x]["p"], d[x]["who"], d[x]["who_h"] = P[x], WHO[x], ABOUT[x]
        t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False) + t[m.end(1):]
        t = re.sub(r'(<p class="muted" data-t="p">).*?(</p>)', lambda k: k.group(1) + P[l] + k.group(2), t, count=1, flags=re.S)
        t = re.sub(r'(<p data-th="who">).*?(</p>)', lambda k: k.group(1) + WHO[l] + k.group(2), t, count=1, flags=re.S)
        t = re.sub(r'(<h2 data-t="who_h">).*?(</h2>)', lambda k: k.group(1) + ABOUT[l] + k.group(2), t, count=1)
        wr(f, t)


def vat():
    for f in ("impressum.html", "tools/legal_pages.py"):
        t = rd(f)
        for l in LANGS:
            t = t.replace(VAT_OLD[l], VAT_NEW[l])
        wr(f, t)


def footer():
    t = rd("assets/gp.js")
    if "about:" not in t:
        for l in ("en", "de", "it", "fr", "es", "pl"):
            t = re.sub(r'(    %s: \{ cta: )' % l, lambda k: '    %s: { about: "%s", cta: ' % (l, ABOUT[l]), t, count=1)
        t = t.replace("""'<div class="wrap">© EUDRzy · <a href="/impressum.html">'""",
                      """'<div class="wrap">© EUDRzy · <a href="' + GP.url("method.html") + '">' + (n.about || "About us") + '</a><a href="mailto:info@eudrzy.com">info@eudrzy.com</a><a href="/impressum.html">'""")
        assert "info@eudrzy.com" in t
        wr("assets/gp.js", t)
    for l in LANGS:
        for name in ("coffee.html", "cocoa.html", "wood.html"):
            f = PRE[l] + name; t = rd(f)
            if "data-about" not in t:
                t = t.replace('<p class="flinks">', '<p class="flinks"><a href="/%smethod.html" data-about>%s</a> · <a href="mailto:info@eudrzy.com">info@eudrzy.com</a> · ' % (PRE[l], ABOUT[l]), 1)
            wr(f, t)


def trust():
    for l in LANGS:
        f = PRE[l] + "index.html"; t = rd(f)
        t = re.sub(r'\n      <p class="trust" data-trust>.*?</p>', "", t)
        i = t.index('id="qc"'); j = t.index("</figure>", i) + len("</figure>")
        t = t[:j] + "\n      " + trust_p(l) + t[j:]
        if ".trust{" not in t:
            t = t.replace("</style>", CSS + "\n</style>", 1)
        wr(f, t)
        for name in ("coffee.html", "cocoa.html", "wood.html"):
            f = PRE[l] + name; t = rd(f)
            t = re.sub(r'\n    <p class="trust" data-trust>.*?</p>', "", t)
            i = t.index('<section id="tool">'); j = t.index("</p>", t.index('class="lead"', i)) + 4
            t = t[:j] + "\n    " + trust_p(l) + t[j:]
            if ".trust{" not in t:
                t = t.replace("</style>", CSS + "\n</style>", 1)
            wr(f, t)

ACR = {  # nomi brevi ufficiali (EUR-Lex / Commissione), verificati il 17/12/2026
 "en": "<b>EUDR</b> = Regulation (EU) 2023/1115 on deforestation-free products",
 "de": "<b>EUDR</b> = EU-Entwaldungsverordnung, Verordnung (EU) 2023/1115 über entwaldungsfreie Erzeugnisse",
 "it": "<b>EUDR</b> = regolamento (UE) 2023/1115 relativo ai prodotti a deforestazione zero",
 "fr": "<b>RDUE</b> (EUDR en anglais) = règlement (UE) 2023/1115 relatif aux produits « zéro déforestation »",
 "es": "<b>EUDR</b> = Reglamento (UE) 2023/1115 sobre productos libres de deforestación",
 "pl": "<b>EUDR</b> = rozporządzenie (UE) 2023/1115 w sprawie produktów niepowodujących wylesiania",
}
ACR_CSS = ".acr{font-size:.95rem;color:var(--ink-soft);margin:.1rem 0 .7rem;line-height:1.4}.acr b{color:var(--ink)}"


def acronym():
    """Significato di EUDR in cima alla home, sotto la riga piccola sopra il titolo."""
    for l in LANGS:
        f = PRE[l] + "index.html"; t = rd(f)
        t = re.sub(r'\n        <p class="acr" data-th="acr">.*?</p>', "", t)
        i = t.index('<p class="kick" data-t="eye">'); j = t.index("</p>", i) + 4
        t = t[:j] + '\n        <p class="acr" data-th="acr">%s</p>' % ACR[l] + t[j:]
        m = re.search(r"GP\.strings = (\{.*?\});\n", t)
        if m:
            d = json.loads(m.group(1))
            for x in LANGS:
                if x in d:
                    d[x]["acr"] = ACR[x]
            t = t[:m.start(1)] + json.dumps(d, ensure_ascii=False) + t[m.end(1):]
        if ".acr{" not in t:
            t = t.replace("</style>", ACR_CSS + "\n</style>", 1)
        wr(f, t)


if __name__ == "__main__":
    method(); vat(); footer(); trust(); acronym()
    print("ok")
