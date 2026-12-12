/* EUDRzy — script comune: lingua, chiamate al motore, sessione, menu, mappa, lettura file. */
(function () {
  var GP = window.GP = {};
  GP.API = "https://geo-engine-eu.onrender.com";

  // ---------- lingua ----------
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } }
  GP.store = store;
  var q = new URLSearchParams(location.search);
  GP.LANGS = ["en", "de", "fr", "it", "es", "pl"].concat(window.GP_EXTRA_LANGS || []);   // pt solo sulle pagine per i produttori
  // pagine con una versione fissa per lingua (/de/, /it/, …): la lingua viene dall'indirizzo
  GP.LOCAL = ["index.html", "coffee.html", "contact.html", "importers.html", "geojson-validator.html", "method.html", "cocoa.html", "wood.html"];
  GP.page = function () { var f = location.pathname.split("/").pop(); return f || "index.html"; };
  GP.url = function (page, l) {
    l = l || GP.lang; var h = "", i = page.indexOf("#"); if (i >= 0) { h = page.slice(i); page = page.slice(0, i); }
    if (GP.LOCAL.indexOf(page) >= 0) return (l === "en" ? "/" : "/" + l + "/") + (page === "index.html" ? "" : page) + h;
    return "/" + page + h;
  };
  GP.lang = window.GP_FIXED_LANG || q.get("lang") || store("gp_lang") || ((navigator.language || "en").slice(0, 2));
  if (GP.LANGS.indexOf(GP.lang) < 0) GP.lang = "en";
  if (window.GP_FIXED_LANG) store("gp_lang", GP.lang);
  // pagina inglese di una pagina tradotta: chi ha scelto un'altra lingua va alla sua versione
  else if (GP.LOCAL.indexOf(GP.page()) >= 0 && GP.lang !== "en") {
    var sp = new URLSearchParams(location.search); sp.delete("lang"); var qs = sp.toString();
    location.replace(GP.url(GP.page(), GP.lang) + (qs ? "?" + qs : "") + location.hash);
  }
  GP.strings = {};
  GP.t = function (k) { var d = GP.strings[GP.lang] || {}; var e = GP.strings.en || {}; return d[k] != null ? d[k] : (e[k] != null ? e[k] : k); };
  GP.applyI18n = function () {
    document.documentElement.lang = GP.lang;
    document.querySelectorAll("[data-t]").forEach(function (el) { el.textContent = GP.t(el.getAttribute("data-t")); });
    document.querySelectorAll("[data-th]").forEach(function (el) { el.innerHTML = GP.t(el.getAttribute("data-th")); });
    document.querySelectorAll("[data-tp]").forEach(function (el) { el.setAttribute("placeholder", GP.t(el.getAttribute("data-tp"))); });
    document.querySelectorAll(".gp-disc").forEach(function (x) { x.textContent = GP.disclaimer(); });
    document.querySelectorAll(".langsel").forEach(function (x) { x.value = GP.lang; });
  };
  GP.setLang = function (l) {
    store("gp_lang", l);
    // pagine con una versione per lingua a indirizzi propri (es. la checklist): si va a quella giusta
    if (window.GP_LANG_URLS && window.GP_LANG_URLS[l] && location.pathname !== window.GP_LANG_URLS[l]) { location.href = window.GP_LANG_URLS[l]; return; }
    if (GP.LOCAL.indexOf(GP.page()) >= 0) { location.href = GP.url(GP.page(), l) + location.hash; return; }
    GP.lang = l; GP.applyI18n(); if (GP.onLang) GP.onLang(l);
  };

  GP.esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };

  // ---------- sessione e chiamate ----------
  GP.session = function (v) { return store("gp_session", v); };
  GP.api = async function (path, opts) {
    opts = opts || {};
    var h = Object.assign({}, opts.headers || {});
    if (opts.body && typeof opts.body !== "string") { opts.body = JSON.stringify(opts.body); h["Content-Type"] = "application/json"; }
    var s = GP.session(); if (s) h.Authorization = "Bearer " + s;
    try { var adm = sessionStorage.getItem("gp_admin"); if (adm) h["X-Admin-Token"] = adm; } catch (e) { }
    var r, tries = opts.retry === false ? 1 : 4, last;
    for (var i = 0; i < tries; i++) {
      try { r = await fetch(GP.API + path, Object.assign({}, opts, { headers: h })); if (r.status !== 502 && r.status !== 503) break; }
      catch (e) { last = e; r = null; }
      if (GP.onWaking) GP.onWaking(i + 1);
      await new Promise(function (res) { setTimeout(res, 12000); });
    }
    if (!r) throw last || new Error("network");
    if (r.status === 401 && s) { GP.session(null); if (GP.onLogout) GP.onLogout(); }
    if (opts.raw) return r;
    var data = null; try { data = await r.json(); } catch (e) { }
    if (!r.ok) { var err = new Error((data && data.detail) || ("HTTP " + r.status)); err.status = r.status; throw err; }
    return data;
  };
  GP.download = async function (path, filename) {
    var r = await GP.api(path, { raw: true });
    if (!r.ok) throw new Error("HTTP " + r.status);
    var b = await r.blob(), a = document.createElement("a");
    a.href = URL.createObjectURL(b); a.download = filename; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  };
  // sveglia il motore (Render free dorme dopo 15 minuti)
  try { fetch(GP.API + "/health").catch(function () { }); } catch (e) { }
  // Statistiche anonime: nessun cookie, nessun dato personale. Rispetta "Do Not Track"
  // e chi ha disattivato il conteggio dal cruscotto (localStorage gp_notrack).
  GP.trackView = function () {
    try {
      if (document.documentElement.hasAttribute("data-notrack")) return;
      if (navigator.doNotTrack === "1" || window.doNotTrack === "1") return;
      if (localStorage.getItem("gp_notrack") === "1") return;
      var q = new URLSearchParams(location.search);
      // niente fuso orario né lingua del browser: il paese lo stima il server dall'IP (§ 25 TDDDG)
      var body = JSON.stringify({ k: "view", p: location.pathname, l: GP.lang, r: document.referrer || "",
        u: [q.get("utm_source") || q.get("ref") || "", q.get("utm_campaign") || ""].filter(Boolean).join("-") });
      var url = GP.API + "/e";
      if (navigator.sendBeacon) navigator.sendBeacon(url, new Blob([body], { type: "text/plain" }));
      else fetch(url, { method: "POST", body: body, keepalive: true }).catch(function () { });
      // Segnale «persona»: alla prima interazione vera (mouse, tocco, tasto, rotella) una volta per pagina.
      // I robot che si spacciano per browser caricano la pagina ma non interagiscono: così si distinguono.
      var EV = ["pointermove", "pointerdown", "touchstart", "keydown", "wheel"], sent = false;
      var human = function () {
        if (sent) return; sent = true;
        EV.forEach(function (n) { window.removeEventListener(n, human, true); });
        var hb = JSON.stringify({ k: "human", p: location.pathname, l: GP.lang });
        if (navigator.sendBeacon) navigator.sendBeacon(url, new Blob([hb], { type: "text/plain" }));
        else fetch(url, { method: "POST", body: hb, keepalive: true }).catch(function () { });
      };
      EV.forEach(function (n) { window.addEventListener(n, human, { capture: true, passive: true }); });
    } catch (e) { }
  };
  window.addEventListener("load", function () { GP.trackView(); });


  // ---------- menu e piè di pagina ----------
  var LEAF = '<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M10 26L47 11L66 19L90 13L87 45C80 60 93 73 86 90L52 86L30 94L8 74L16 52Z" style="fill:#1E6A48;stroke:#1E6A48" stroke-width="5" stroke-linejoin="round"/><path d="M30 52L45 66L71 36" fill="none" style="stroke:var(--ground,#F6F7F4)" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var NAV = {
    en: { about: "About us", cta: "Free check", login: "Sign in", check: "Free check", geo: "GeoJSON check", pricing: "Free & contact", importers: "For importers", app: "My account", impressum: "Legal notice", privacy: "Privacy", terms: "Terms", method: "Methodology", report: "Report content" },
    de: { about: "Über uns", cta: "Gratis-Check", login: "Anmelden", check: "Gratis-Check", geo: "GeoJSON-Prüfung", pricing: "Kostenlos & Kontakt", importers: "Für Importeure", app: "Mein Konto", impressum: "Impressum", privacy: "Datenschutz", terms: "AGB", method: "Methodik", report: "Inhalt melden" },
    it: { about: "Chi siamo", cta: "Verifica gratis", login: "Accedi", check: "Controllo gratuito", geo: "Verifica GeoJSON", pricing: "Gratis e contatti", importers: "Per importatori", app: "Il mio account", impressum: "Note legali", privacy: "Privacy", terms: "Termini", method: "Metodologia", report: "Segnala un contenuto" },
    fr: { about: "Qui sommes-nous", cta: "Vérification gratuite", login: "Connexion", check: "Vérification gratuite", geo: "Vérification GeoJSON", pricing: "Gratuit & contact", importers: "Pour les importateurs", app: "Mon compte", impressum: "Mentions légales", privacy: "Confidentialité", terms: "Conditions", method: "Méthodologie", report: "Signaler un contenu" },
    es: { about: "Quiénes somos", cta: "Verificación gratuita", login: "Acceder", check: "Verificación gratuita", geo: "Validador GeoJSON", pricing: "Gratis y contacto", importers: "Para importadores", app: "Mi cuenta", impressum: "Aviso legal", privacy: "Privacidad", terms: "Condiciones", method: "Metodología", report: "Denunciar contenido" },
    pl: { about: "O nas", cta: "Bezpłatna weryfikacja", login: "Zaloguj", check: "Bezpłatna weryfikacja", geo: "Walidator GeoJSON", pricing: "Za darmo i kontakt", importers: "Dla importerów", app: "Moje konto", impressum: "Nota prawna", privacy: "Prywatność", terms: "Regulamin", method: "Metodologia", report: "Zgłoś treść" },
    pt: { cta: "Verificação grátis", login: "Entrar", check: "Verificação grátis", geo: "Validador GeoJSON", pricing: "Grátis e contato", importers: "Para importadores", app: "Minha conta", impressum: "Aviso legal", privacy: "Privacidade", terms: "Termos", method: "Metodologia", report: "Denunciar conteúdo" }
  };
  // il nome non va mai da solo: sempre con la frase che spiega cosa fa
  var TAG = { en: "Easy EUDR check: coffee, cocoa, wood", de: "EUDR-Prüfung leicht gemacht: Kaffee, Kakao, Holz", it: "Verifica EUDR facile: caffè, cacao, legno",
    fr: "Vérification EUDR facile : café, cacao, bois", es: "Verificación EUDR fácil: café, cacao, madera", pl: "Łatwa weryfikacja EUDR: kawa, kakao, drewno",
    pt: "Verificação EUDR fácil: café, cacau, madeira" };
  // regola fissa: servizio privato, nessun legame con la Commissione europea (piè di pagina e PDF)
  var PRIV = { en: "Private service, not affiliated with the European Commission.", de: "Privater Dienst, nicht mit der Europäischen Kommission verbunden.",
    it: "Servizio privato, non collegato alla Commissione europea.", fr: "Service privé, sans lien avec la Commission européenne.",
    es: "Servicio privado, sin vínculo con la Comisión Europea.", pl: "Usługa prywatna, niezwiązana z Komisją Europejską.",
    pt: "Serviço privado, sem vínculo com a Comissão Europeia." };
  GP.priv = function () { return PRIV[GP.lang] || PRIV.en; };
  var LANGNAME = { en: "EN · English", de: "DE · Deutsch", fr: "FR · Français", it: "IT · Italiano", es: "ES · Español", pl: "PL · Polski", pt: "PT · Português" };
  GP.tagline = function () { return TAG[GP.lang] || TAG.en; };
  var DISC = {
    en: "Automated screening on third-party satellite data – not a certificate and not legal advice. The due diligence remains with the operator. Data: UMD/Hansen tree cover loss, JRC Global Forest Cover 2020, WRI/Google DeepMind drivers, LandMark (via Global Forest Watch, CC BY 4.0); Natural Earth borders.",
    de: "Automatisiertes Screening auf Satellitendaten Dritter – kein Zertifikat und keine Rechtsberatung. Die Sorgfaltspflicht bleibt beim Marktteilnehmer. Daten: UMD/Hansen Baumverlust, JRC Global Forest Cover 2020, WRI/Google DeepMind Ursachen, LandMark (über Global Forest Watch, CC BY 4.0); Grenzen: Natural Earth.",
    it: "Screening automatico su dati satellitari di terzi – non è un certificato né una consulenza legale. La due diligence resta dell'operatore. Dati: UMD/Hansen perdita di copertura arborea, JRC Global Forest Cover 2020, cause WRI/Google DeepMind, LandMark (via Global Forest Watch, CC BY 4.0); confini Natural Earth.",
    fr: "Analyse automatisée sur des données satellitaires de tiers – ni certificat ni conseil juridique. La diligence raisonnée reste à la charge de l'opérateur. Données : UMD/Hansen perte de couvert arboré, JRC Global Forest Cover 2020, causes WRI/Google DeepMind, LandMark (via Global Forest Watch, CC BY 4.0) ; frontières Natural Earth.",
    es: "Análisis automático con datos satelitales de terceros: no es un certificado ni asesoramiento jurídico. La diligencia debida corresponde al operador. Datos: UMD/Hansen pérdida de cobertura arbórea, JRC Global Forest Cover 2020, causas WRI/Google DeepMind, LandMark (vía Global Forest Watch, CC BY 4.0); fronteras Natural Earth.",
    pt: "Triagem automática com dados de satélite de terceiros – não é um certificado nem aconselhamento jurídico. A diligência devida cabe ao operador. Dados: UMD/Hansen perda de cobertura arbórea, JRC Global Forest Cover 2020, causas WRI/Google DeepMind, LandMark (via Global Forest Watch, CC BY 4.0); fronteiras Natural Earth.",
    pl: "Automatyczna analiza danych satelitarnych stron trzecich – nie jest certyfikatem ani poradą prawną. Obowiązek należytej staranności spoczywa na podmiocie. Dane: UMD/Hansen utrata pokrywy drzewnej, JRC Global Forest Cover 2020, przyczyny WRI/Google DeepMind, LandMark (przez Global Forest Watch, CC BY 4.0); granice Natural Earth."
  };
  GP.disclaimer = function () { return DISC[GP.lang] || DISC.en; };
  GP.nav = function () {
    var n = NAV[GP.lang] || NAV.en, el = document.getElementById("gpnav"), ft = document.getElementById("gpfoot");
    if (el) el.innerHTML = '<div class="in"><a class="logo" href="' + GP.url("index.html") + '">' + LEAF + '<span class="nm">EUDRzy<small class="tg">' + GP.tagline() + '</small></span></a>' +
      // stessa barra delle pagine caffè/cacao/legno: link, «Accedi», pulsante verde «Verifica gratis», lingua
      '<a class="l" href="' + GP.url("contact.html") + '">' + n.pricing + '</a>' +
      '<a class="l" href="' + GP.url("geojson-validator.html") + '">' + n.geo + '</a>' + '<a class="l" href="' + GP.url("importers.html") + '">' + n.importers + '</a>' +
      '<a class="l" href="/app.html">' + n.login + '</a><a class="btn sm" href="' + GP.url("index.html#qc") + '">' + n.cta + '</a>' +
      '<select class="langsel" aria-label="Language">' + GP.LANGS.map(function (l) { return '<option value="' + l + '">' + LANGNAME[l] + '</option>'; }).join("") + '</select></div>';
    if (ft) ft.innerHTML = '<div class="wrap">© EUDRzy · <a href="' + GP.url("method.html") + '">' + (n.about || "About us") + '</a><a href="mailto:info@eudrzy.com">info@eudrzy.com</a><a href="/impressum.html">' + n.impressum + '</a><a href="/privacy.html">' + n.privacy +
      '</a><a href="/terms.html">' + n.terms + '</a><a href="/report.html?u=' + encodeURIComponent(location.href) + '" rel="nofollow">' + n.report + '</a>' +
      '<a href="' + GP.url("cocoa.html") + '">' + ({ de: "EUDR Kakao", it: "EUDR cacao", fr: "EUDR cacao", es: "EUDR cacao", pl: "EUDR kakao" }[GP.lang] || "EUDR cocoa") + '</a>' +
      '<a href="' + GP.url("wood.html") + '">' + ({ de: "EUDR Holz", it: "EUDR legno", fr: "EUDR bois", es: "EUDR madera", pl: "EUDR drewno" }[GP.lang] || "EUDR wood") + '</a>' +
      (GP.lang === "de" ? '<a href="/eudr-kaffee-roesterei.html">EUDR-Leitfaden</a>' : '<a href="/eudr-coffee-roasters.html">' + ({ it: "Guida EUDR", fr: "Guide EUDR", es: "Guía EUDR", pl: "Przewodnik EUDR" }[GP.lang] || "EUDR guide") + '</a>') + '<div style="margin-top:.4rem">EUDRzy — ' + GP.tagline() + ' · <a href="mailto:info@eudrzy.com">info@eudrzy.com</a></div><div class="priv" style="margin-top:.3rem">' + GP.priv() + '</div></div>';
    document.querySelectorAll(".langsel").forEach(function (x) { x.value = GP.lang; x.onchange = function () { GP.setLang(x.value); GP.nav(); }; });
  };

  // ---------- esiti ----------
  var V = {
    en: { OK: "No forest loss detected", OK_NO_FOREST_2020: "No forest in 2020", A_RISCHIO: "At risk — review", DATI_MANCANTI: "Data needed", none: "Not checked", alta: "high confidence", media: "medium confidence", bassa: "low confidence" },
    de: { OK: "Kein Waldverlust erkannt", OK_NO_FOREST_2020: "Kein Wald 2020", A_RISCHIO: "Risiko — prüfen", DATI_MANCANTI: "Daten fehlen", none: "Nicht geprüft", alta: "hohe Sicherheit", media: "mittlere Sicherheit", bassa: "geringe Sicherheit" },
    it: { OK: "Nessuna perdita forestale rilevata", OK_NO_FOREST_2020: "Nessuna foresta nel 2020", A_RISCHIO: "A rischio — da rivedere", DATI_MANCANTI: "Dati mancanti", none: "Non verificato", alta: "confidenza alta", media: "confidenza media", bassa: "confidenza bassa" },
    fr: { OK: "Aucune perte forestière détectée", OK_NO_FOREST_2020: "Pas de forêt en 2020", A_RISCHIO: "À risque — à examiner", DATI_MANCANTI: "Données manquantes", none: "Non vérifiée", alta: "confiance élevée", media: "confiance moyenne", bassa: "confiance faible" },
    es: { OK: "Sin pérdida forestal detectada", OK_NO_FOREST_2020: "Sin bosque en 2020", A_RISCHIO: "En riesgo — revisar", DATI_MANCANTI: "Faltan datos", none: "No verificada", alta: "confianza alta", media: "confianza media", bassa: "confianza baja" },
    pt: { OK: "Nenhuma perda florestal detectada", OK_NO_FOREST_2020: "Sem floresta em 2020", A_RISCHIO: "Em risco — revisar", DATI_MANCANTI: "Faltam dados", none: "Não verificada", alta: "confiança alta", media: "confiança média", bassa: "confiança baixa" },
    pl: { OK: "Nie wykryto utraty lasu", OK_NO_FOREST_2020: "Brak lasu w 2020 r.", A_RISCHIO: "Ryzyko — do weryfikacji", DATI_MANCANTI: "Brak danych", none: "Niezweryfikowana", alta: "wysoka pewność", media: "średnia pewność", bassa: "niska pewność" }
  };
  GP.vtext = function (v) { var d = V[GP.lang] || V.en; return d[v || "none"] || v; };
  GP.vclass = function (v) { return v === "OK" || v === "OK_NO_FOREST_2020" ? "ok" : v === "A_RISCHIO" ? "risk" : "miss"; };
  GP.vchip = function (v, c) { return '<span class="chip ' + GP.vclass(v) + '">' + GP.esc(GP.vtext(v)) + '</span>' + (c ? ' <span class="chip">' + GP.esc(GP.vtext(c)) + '</span>' : ''); };
  GP.color = function (v) { var c = GP.vclass(v); return c === "ok" ? "#2F8D5E" : c === "risk" ? "#C0432F" : "#C8891A"; };

  // ---------- mappa ----------
  GP.map = function (id) {
    var m = window.L.map(id, { scrollWheelZoom: false }).setView([5, 10], 2);
    if (window.GPMap) window.GPMap.decorate(m, GP.lang);
    else window.L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 18, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(m);
    var layer = window.L.layerGroup().addTo(m);
    return {
      map: m, draw: function (items) {
        layer.clearLayers(); var pts = [];
        items.forEach(function (it) {
          var col = GP.color(it.verdict);
          if (it.geometry) { try { window.L.geoJSON(it.geometry, { style: { color: col, weight: 2, fillOpacity: .25 } }).addTo(layer); } catch (e) { } }
          if (it.lat != null && it.lng != null && !isNaN(it.lat) && !isNaN(it.lng)) {
            var mk = window.L.circleMarker([it.lat, it.lng], { radius: 7, color: "#fff", weight: 2, fillColor: col, fillOpacity: 1 }).addTo(layer);
            mk.bindTooltip(String(it.label || ""), { permanent: !!it.label, direction: "right", offset: [10, 0], className: "plot-label" });
            pts.push([it.lat, it.lng]);
          }
        });
        if (pts.length) { try { m.fitBounds(pts, { padding: [34, 34], maxZoom: pts.length === 1 ? 11 : 7 }); } catch (e) { } }
        setTimeout(function () { m.invalidateSize(); }, 50);
      }
    };
  };

  // ---------- lettura file (GeoJSON, KML, CSV) ----------
  function centroid(g) {
    var pts = [];
    (function walk(c) { if (typeof c[0] === "number") pts.push(c); else if (typeof c[0][0] === "number") { var r = c.slice(); if (r.length > 1 && r[0][0] === r[r.length - 1][0] && r[0][1] === r[r.length - 1][1]) r.pop(); r.forEach(function (p) { pts.push(p); }); } else c.forEach(walk); })(g.coordinates || []);
    if (!pts.length) return [NaN, NaN];
    var x = 0, y = 0; pts.forEach(function (p) { x += p[0]; y += p[1]; }); return [y / pts.length, x / pts.length];
  }
  function areaHa(g) {
    if (!g || (g.type !== "Polygon" && g.type !== "MultiPolygon")) return null;
    var polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates, tot = 0;
    polys.forEach(function (poly) { poly.forEach(function (ring, ri) { var lat0 = ring[0][1] * Math.PI / 180, kx = 111320 * Math.cos(lat0), ky = 110540, a = 0; for (var i = 0; i < ring.length - 1; i++) { a += (ring[i][0] * kx) * (ring[i + 1][1] * ky) - (ring[i + 1][0] * kx) * (ring[i][1] * ky); } tot += (ri === 0 ? 1 : -1) * Math.abs(a) / 2; }); });
    return Math.round(tot / 1000) / 10;
  }
  function pick(o, keys) { for (var i = 0; i < keys.length; i++) { if (o[keys[i]] != null && o[keys[i]] !== "") return o[keys[i]]; } return ""; }
  function featureToPlot(f, n) {
    var pr = f.properties || {}, g = f.geometry; if (!g) return null;
    var ref = String(pick(pr, ["plot_id", "id", "ID", "name", "Name", "plot", "ref"]) || ("PLOT-" + (n + 1)));
    var c = String(pick(pr, ["country", "origine", "origin", "Country", "ProducerCountry"]) || "");
    var a = parseFloat(pick(pr, ["area_ha", "area", "Area", "ha"]));
    var producer = String(pick(pr, ["producer", "ProducerName", "farmer", "farm"]) || "");
    if (g.type === "Point") return { ref: ref, country: c, lat: g.coordinates[1], lng: g.coordinates[0], area_ha: isNaN(a) ? null : a, producer: producer };
    var ce = centroid(g); return { ref: ref, country: c, lat: +ce[0].toFixed(6), lng: +ce[1].toFixed(6), area_ha: isNaN(a) ? areaHa(g) : a, geometry: g, producer: producer };
  }
  GP.parseFile = function (name, txt) {
    name = name.toLowerCase();
    if (name.endsWith(".kml")) {
      var doc = new DOMParser().parseFromString(txt, "text/xml"), out = [];
      Array.prototype.forEach.call(doc.getElementsByTagName("Placemark"), function (pm, n) {
        var nm = ((pm.getElementsByTagName("name")[0] || {}).textContent || ("PLOT-" + (n + 1))).trim();
        var polys = Array.prototype.map.call(pm.getElementsByTagName("Polygon"), function (pg) {
          return Array.prototype.map.call(pg.getElementsByTagName("coordinates"), function (cn) { return cn.textContent.trim().split(/\s+/).map(function (t) { var v = t.split(","); return [parseFloat(v[0]), parseFloat(v[1])]; }); });
        });
        if (polys.length) { out.push(featureToPlot({ properties: { name: nm }, geometry: polys.length === 1 ? { type: "Polygon", coordinates: polys[0] } : { type: "MultiPolygon", coordinates: polys } }, n)); return; }
        var pt = pm.getElementsByTagName("Point")[0];
        if (pt) { var v = pt.textContent.trim().split(","); out.push({ ref: nm, country: "", lat: parseFloat(v[1]), lng: parseFloat(v[0]) }); }
      });
      return out.filter(Boolean);
    }
    if (name.endsWith(".csv") || name.endsWith(".txt")) {
      var lines = txt.replace(/\r/g, "").split("\n").filter(function (l) { return l.trim(); }); if (lines.length < 2) return [];
      var sep = lines[0].indexOf(";") >= 0 && lines[0].indexOf(",") < 0 ? ";" : ",";
      var h = lines[0].split(sep).map(function (x) { return x.trim().toLowerCase(); });
      var ix = function (names) { for (var i = 0; i < names.length; i++) { var k = h.indexOf(names[i]); if (k >= 0) return k; } return -1; };
      var iId = ix(["plot_id", "id", "name", "ref"]), iC = ix(["country", "origine", "origin", "paese", "land"]), iLat = ix(["lat", "latitude", "latitudine"]), iLng = ix(["lng", "lon", "long", "longitude", "longitudine"]), iA = ix(["area_ha", "area", "ha"]), iP = ix(["producer", "produttore", "farm"]);
      return lines.slice(1).map(function (l, n) {
        var v = l.split(sep); var g = function (i) { return i >= 0 ? (v[i] || "").trim() : ""; };
        var a = parseFloat(g(iA).replace(",", ".")), la = parseFloat(g(iLat).replace(",", ".")), lo = parseFloat(g(iLng).replace(",", "."));
        return { ref: g(iId) || ("PLOT-" + (n + 1)), country: g(iC), lat: isNaN(la) ? null : la, lng: isNaN(lo) ? null : lo, area_ha: isNaN(a) ? null : a, producer: g(iP) };
      });
    }
    var j = JSON.parse(txt);
    var feats = j.type === "FeatureCollection" ? j.features : (j.type === "Feature" ? [j] : [{ properties: {}, geometry: j }]);
    return feats.map(featureToPlot).filter(Boolean);
  };
})();

/* «Cosa fare adesso» per gli appezzamenti a rischio (dati next_steps del motore) */
(function () {
  var GP = window.GP; if (!GP) return;
  var NSL = {en:{copy:"Copy text",copied:"Copied",mail:"Open in email",ml:"Language"},de:{copy:"Text kopieren",copied:"Kopiert",mail:"In E-Mail öffnen",ml:"Sprache"},it:{copy:"Copia il testo",copied:"Copiato",mail:"Apri nell'email",ml:"Lingua"},fr:{copy:"Copier le texte",copied:"Copié",mail:"Ouvrir dans l'e-mail",ml:"Langue"},es:{copy:"Copiar el texto",copied:"Copiado",mail:"Abrir en el correo",ml:"Idioma"},pl:{copy:"Kopiuj tekst",copied:"Skopiowano",mail:"Otwórz w e-mailu",ml:"Język"}};
  var MLN = {en:"English",es:"Español",pt:"Português",de:"Deutsch",it:"Italiano",fr:"Français",pl:"Polski"};
  GP.nsHtml = function (ns, id) {
    if (!ns || !ns.steps) return "";
    var esc = GP.esc, N = NSL[GP.lang] || NSL.en, keys = Object.keys(ns.messages || {});
    var fill = function (x) { return String(x).split("{plot}").join(id || ""); }, first = keys.indexOf(GP.lang) >= 0 ? GP.lang : keys[0];
    return '<details class="gp-ns" open><summary>' + esc(ns.title) + '</summary><ol>' + ns.steps.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ol>' +
      (keys.length ? '<div class="nsmsg"><b>' + esc(ns.message_title) + '</b> <select class="nsl" aria-label="' + esc(N.ml) + '">' + keys.map(function (k) { return '<option value="' + k + '"' + (k === first ? ' selected' : '') + '>' + MLN[k] + '</option>'; }).join('') + '</select>' +
        keys.map(function (k) { var m = ns.messages[k]; return '<div class="nsm" data-l="' + k + '"' + (k === first ? '' : ' hidden') + '><p class="nss">' + esc(fill(m.subject)) + '</p><pre>' + esc(fill(m.body)) + '</pre>' +
          '<button type="button" class="btn ghost sm nscopy">' + esc(N.copy) + '</button> <a class="btn ghost sm" href="mailto:?subject=' + encodeURIComponent(fill(m.subject)) + '&body=' + encodeURIComponent(fill(m.body)) + '">' + esc(N.mail) + '</a></div>'; }).join('') + '</div>' : '') +
      '<p class="nsn">' + esc(ns.note) + '</p></details>';
  };
  document.addEventListener('change', function (e) { if (!e.target.classList || !e.target.classList.contains('nsl') || !e.target.closest('.gp-ns')) return;
    e.target.closest('.nsmsg').querySelectorAll('.nsm').forEach(function (d) { d.hidden = d.getAttribute('data-l') !== e.target.value; }); });
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('.gp-ns .nscopy'); if (!b) return; var d = b.closest('.nsm');
    try { navigator.clipboard.writeText(d.querySelector('.nss').textContent + "\n\n" + d.querySelector('pre').textContent).then(function () { b.textContent = (NSL[GP.lang] || NSL.en).copied; }); } catch (err) {} });
})();
