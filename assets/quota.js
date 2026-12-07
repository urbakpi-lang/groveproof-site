/* EUDRzy — limite delle verifiche gratuite sulle pagine caffè, cacao e legno (stessa quota della home):
   5 file ogni 30 giorni senza account, fino a 25 appezzamenti per file. Con account nessun limite di file.
   Uso: GPQ.init(apiUrl, lang, elementoRiga); GPQ.h(headers) aggiunge accesso; GPQ.handle(res, data) -> messaggio o null. */
(function () {
  var S = {
    en: { left: "%n of %t free checks left without an account", none: "No free checks left without an account", user: "Signed in: unlimited checks", more: "More with a free account",
      quota: "You have used your %t free checks. Create a free account to keep checking: no payment data, no subscription. Or wait: a check is freed 30 days after it was used.",
      cap: "Without an account you can check up to %m plots at a time. Remove some rows or create a free account.", btn: "Create a free account" },
    de: { left: "Noch %n von %t kostenlosen Prüfungen ohne Konto", none: "Keine kostenlosen Prüfungen ohne Konto mehr", user: "Angemeldet: unbegrenzte Prüfungen", more: "Mehr mit einem kostenlosen Konto",
      quota: "Sie haben Ihre %t kostenlosen Prüfungen genutzt. Mit einem kostenlosen Konto prüfen Sie weiter: keine Zahlungsdaten, kein Abo. Oder warten: eine Prüfung wird 30 Tage nach der Nutzung wieder frei.",
      cap: "Ohne Konto können Sie bis zu %m Grundstücke auf einmal prüfen. Entfernen Sie Zeilen oder legen Sie ein kostenloses Konto an.", btn: "Kostenloses Konto anlegen" },
    it: { left: "Ti restano %n verifiche gratuite su %t senza account", none: "Verifiche gratuite senza account esaurite", user: "Accesso effettuato: verifiche illimitate", more: "Di più con un account gratuito",
      quota: "Hai usato le tue %t verifiche gratuite. Crea un account gratuito per continuare: nessun dato di pagamento, nessun abbonamento. Oppure aspetta: ogni verifica torna disponibile 30 giorni dopo l'uso.",
      cap: "Senza account puoi verificare fino a %m appezzamenti alla volta. Togli qualche riga o crea un account gratuito.", btn: "Crea un account gratuito" },
    fr: { left: "Encore %n vérifications gratuites sur %t sans compte", none: "Plus de vérifications gratuites sans compte", user: "Connecté : vérifications illimitées", more: "Plus avec un compte gratuit",
      quota: "Vous avez utilisé vos %t vérifications gratuites. Créez un compte gratuit pour continuer : sans données de paiement, sans abonnement. Ou attendez : une vérification se libère 30 jours après son utilisation.",
      cap: "Sans compte, vous pouvez vérifier jusqu'à %m parcelles à la fois. Supprimez des lignes ou créez un compte gratuit.", btn: "Créer un compte gratuit" },
    es: { left: "Le quedan %n de %t verificaciones gratuitas sin cuenta", none: "Sin verificaciones gratuitas sin cuenta", user: "Sesión iniciada: verificaciones ilimitadas", more: "Más con una cuenta gratuita",
      quota: "Ha usado sus %t verificaciones gratuitas. Cree una cuenta gratuita para seguir: sin datos de pago, sin suscripción. O espere: cada verificación se libera 30 días después de usarla.",
      cap: "Sin cuenta puede verificar hasta %m parcelas a la vez. Quite algunas filas o cree una cuenta gratuita.", btn: "Crear una cuenta gratuita" },
    pl: { left: "Pozostało %n z %t bezpłatnych weryfikacji bez konta", none: "Brak bezpłatnych weryfikacji bez konta", user: "Zalogowano: weryfikacje bez limitu", more: "Więcej z bezpłatnym kontem",
      quota: "Wykorzystano %t bezpłatnych weryfikacji. Załóż bezpłatne konto, aby kontynuować: bez danych płatniczych i abonamentu. Albo poczekaj: weryfikacja zwalnia się 30 dni po użyciu.",
      cap: "Bez konta możesz sprawdzić do %m działek naraz. Usuń kilka wierszy lub załóż bezpłatne konto.", btn: "Załóż bezpłatne konto" }
  };
  var api = "", lang = "en", el = null;
  function T(k, o) { var d = S[lang] || S.en, s = d[k] || S.en[k]; Object.keys(o || {}).forEach(function (x) { s = s.split("%" + x).join(o[x]); }); return s; }
  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function get(k, ss) { try { return (ss ? sessionStorage : localStorage).getItem(k) || ""; } catch (e) { return ""; } }
  var Q = window.GPQ = {
    h: function (h) {
      h = h || {}; var s = get("gp_session"), a = get("gp_admin", true);
      if (s) h.Authorization = "Bearer " + s;
      if (a) h["X-Admin-Token"] = a;
      return h;
    },
    show: function (q) {
      if (!el || !q) return;
      if (q.logged_in) { el.innerHTML = esc(T("user")); return; }
      el.innerHTML = esc(q.left > 0 ? T("left", { n: q.left, t: q.limit }) : T("none")) + ' · <a href="/app.html">' + esc(T("more")) + "</a>";
    },
    refresh: function () {
      if (!api) return;
      fetch(api + "/quick/quota", { headers: Q.h({}) }).then(function (r) { return r.ok ? r.json() : null; }).then(Q.show).catch(function () { });
    },
    // risposta di /check: null se va bene, altrimenti HTML del messaggio da mostrare
    handle: function (res, data) {
      var d = data && data.detail;
      if (res.status === 429 && d && d.code === "quota") { Q.show({ logged_in: false, left: 0, limit: d.limit }); return esc(T("quota", { t: d.limit || 5 })) + ' <a class="btn sm" href="/app.html">' + esc(T("btn")) + "</a>"; }
      if (res.status === 413 && d && d.max) return esc(T("cap", { m: d.max })) + ' <a class="btn sm" href="/app.html">' + esc(T("btn")) + "</a>";
      if (data && data.quota) Q.show(data.quota);
      return null;
    },
    init: function (apiUrl, l, line) { api = (apiUrl || "").replace(/\/$/, ""); lang = l || "en"; el = line; Q.refresh(); }
  };
})();
