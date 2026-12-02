// Genera le versioni fisse per lingua (/de/, /it/, /fr/, /es/, /pl/) di index, pricing e importers.
// Le traduzioni vengono dai dizionari già presenti nelle pagine; il testo viene scritto nell'HTML,
// così Google vede ogni lingua. Aggiunge canonical e hreflang anche alle pagine inglesi alla radice.
// Uso: node build-lang.mjs /percorso/del/sito
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { parseHTML } from "linkedom";

const SITE = process.argv[2];
const BASE = "https://eudrzy.com";
const LANGS = ["de", "fr", "it", "es", "pl"];
const ALL = ["en", ...LANGS];
const LOCALE = { en: "en_GB", de: "de_DE", fr: "fr_FR", it: "it_IT", es: "es_ES", pl: "pl_PL" };
const PAGES = ["index.html", "coffee.html", "pricing.html", "importers.html", "geojson-validator.html", "method.html", "cocoa.html", "wood.html"];

const META = {
  "coffee.html": {
    de: ["EUDRzy — EUDR-Entwaldungscheck für Kaffee | kostenlos", "Prüfen Sie kostenlos per Satellit, ob die Herkunftsgrundstücke Ihres Kaffees nach dem 31.12.2020 entwaldet wurden, und führen Sie EUDR-Aufzeichnungen und DDS-Referenznummern an einem Ort."],
    it: ["EUDRzy — Verifica EUDR per il caffè | gratuita", "Verifica gratis via satellite se gli appezzamenti d'origine del tuo caffè sono stati deforestati dopo il 31/12/2020 e tieni in un unico posto registri EUDR e numeri di riferimento DDS."],
    fr: ["EUDRzy — Vérification EUDR du café | gratuite", "Vérifiez gratuitement par satellite si les parcelles d'origine de votre café ont été déboisées après le 31/12/2020 et conservez au même endroit vos registres EUDR et numéros de référence DDS."],
    es: ["EUDRzy — Verificación EUDR del café | gratuita", "Compruebe gratis por satélite si las parcelas de origen de su café se deforestaron después del 31/12/2020 y guarde en un solo lugar sus registros EUDR y números de referencia DDS."],
    pl: ["EUDRzy — Weryfikacja EUDR kawy | bezpłatna", "Sprawdź bezpłatnie przez satelitę, czy działki pochodzenia Twojej kawy zostały wylesione po 31.12.2020 r., i przechowuj w jednym miejscu rejestry EUDR i numery referencyjne DDS."],
  },
  "pricing.html": {
    de: ["Kostenlos & Kontakt — EUDRzy · EUDR-Check für Kaffee", "EUDRzy ist kostenlos: EUDR-Satellitencheck, Register der Chargen und DDS-Nummern, PDF-Berichte. Kein Abo, keine Zahlungsdaten. Kontaktformular."],
    it: ["Gratis e contatti — EUDRzy · Verifica EUDR per il caffè", "EUDRzy è gratuito: verifica satellitare EUDR, registro di lotti e numeri DDS, report PDF. Nessun abbonamento, nessun dato di pagamento. Modulo di contatto."],
    fr: ["Gratuit & contact — EUDRzy · Vérification EUDR du café", "EUDRzy est gratuit : vérification satellitaire EUDR, registre des lots et numéros DDS, rapports PDF. Sans abonnement ni données de paiement. Formulaire de contact."],
    es: ["Gratis y contacto — EUDRzy · Verificación EUDR del café", "EUDRzy es gratuito: verificación satelital EUDR, registro de lotes y números DDS, informes PDF. Sin suscripción ni datos de pago. Formulario de contacto."],
    pl: ["Za darmo i kontakt — EUDRzy · Weryfikacja EUDR kawy", "EUDRzy jest bezpłatny: satelitarna weryfikacja EUDR, rejestr partii i numerów DDS, raporty PDF. Bez abonamentu i danych płatniczych. Formularz kontaktowy."],
  },
  "importers.html": {
    de: ["Für Importeure und Exporteure — EUDRzy · EUDR-Daten für Röstereien", "Einmal ein Herkunftsprofil veröffentlichen statt hunderte E-Mails beantworten: DDS-Nummern und per Satellit geprüfte Grundstücke für alle Röster-Kunden."],
    it: ["Per importatori ed esportatori — EUDRzy · Dati EUDR per le torrefazioni", "Pubblica un unico profilo d'origine invece di rispondere a centinaia di email: numeri DDS e appezzamenti controllati via satellite per tutte le torrefazioni clienti."],
    fr: ["Pour importateurs et exportateurs — EUDRzy · Données EUDR pour les torréfacteurs", "Publiez un seul profil d'origine au lieu de répondre à des centaines d'e-mails : numéros DDS et parcelles contrôlées par satellite pour tous vos clients torréfacteurs."],
    es: ["Para importadores y exportadores — EUDRzy · Datos EUDR para tostadores", "Publique un único perfil de origen en lugar de responder cientos de correos: números DDS y parcelas revisadas por satélite para todos sus clientes tostadores."],
    pl: ["Dla importerów i eksporterów — EUDRzy · Dane EUDR dla palarni", "Opublikuj jeden profil pochodzenia zamiast odpowiadać na setki e-maili: numery DDS i działki sprawdzone satelitarnie dla wszystkich klientów-palarni."],
  },
  "geojson-validator.html": {
    de: ["EUDR-GeoJSON-Prüfung für TRACES — kostenlos im Browser | EUDRzy", "Geolokalisierungsdateien für TRACES prüfen und korrigieren: Polygone, 6 Nachkommastellen, ISO2-Ländercodes, 4-ha-Regel, 25-MB-Grenze. GeoJSON, KML, CSV. Kostenlos, nichts wird hochgeladen."],
    it: ["Validatore GeoJSON EUDR per TRACES — gratis nel browser | EUDRzy", "Controlla e correggi i file di geolocalizzazione per TRACES: poligoni, 6 decimali, codici paese ISO2, regola dei 4 ha, limite di 25 MB. GeoJSON, KML, CSV. Gratis, nulla viene caricato."],
    fr: ["Validateur GeoJSON EUDR pour TRACES — gratuit dans le navigateur | EUDRzy", "Vérifiez et corrigez vos fichiers de géolocalisation pour TRACES : polygones, 6 décimales, codes pays ISO2, règle des 4 ha, limite de 25 Mo. GeoJSON, KML, CSV. Gratuit, rien n'est téléversé."],
    es: ["Validador GeoJSON EUDR para TRACES — gratis en el navegador | EUDRzy", "Compruebe y corrija archivos de geolocalización para TRACES: polígonos, 6 decimales, códigos de país ISO2, regla de 4 ha, límite de 25 MB. GeoJSON, KML, CSV. Gratis, no se sube nada."],
    pl: ["Walidator GeoJSON EUDR dla TRACES — bezpłatnie w przeglądarce | EUDRzy", "Sprawdź i popraw pliki geolokalizacji dla TRACES: wielokąty, 6 miejsc po przecinku, kody krajów ISO2, zasada 4 ha, limit 25 MB. GeoJSON, KML, CSV. Bezpłatnie, nic nie jest przesyłane."],
  },
  "method.html": {
    de: ["Über EUDRzy und Methodik der EUDR-Prüfung | EUDRzy", "Wer EUDRzy betreibt, welche Satellitendaten genutzt werden (JRC GFC2020, UMD/Hansen, WRI-Ursachen), wie Ergebnisse und Schwellen funktionieren und wo die Grenzen eines EUDR-Screenings liegen."],
    it: ["Chi siamo e metodo della verifica EUDR | EUDRzy", "Chi gestisce EUDRzy, quali dati satellitari usa (JRC GFC2020, UMD/Hansen, cause WRI), come funzionano esiti e soglie e quali sono i limiti di uno screening EUDR."],
    fr: ["À propos de EUDRzy et méthodologie de la vérification EUDR | EUDRzy", "Qui gère EUDRzy, quelles données satellitaires sont utilisées (JRC GFC2020, UMD/Hansen, causes WRI), comment fonctionnent résultats et seuils, et les limites d'une analyse EUDR."],
    es: ["Quiénes somos y metodología de la verificación EUDR | EUDRzy", "Quién gestiona EUDRzy, qué datos satelitales usa (JRC GFC2020, UMD/Hansen, causas WRI), cómo funcionan resultados y umbrales y cuáles son los límites de un análisis EUDR."],
    pl: ["O EUDRzy i metodologia weryfikacji EUDR | EUDRzy", "Kto prowadzi EUDRzy, jakich danych satelitarnych używa (JRC GFC2020, UMD/Hansen, przyczyny WRI), jak działają wyniki i progi oraz jakie są ograniczenia analizy EUDR."],
  },
};

// titoli e descrizioni delle pagine per materia prima (generati da tools/build_commodity.py)
for (const f of ["commodity_meta.json", "home_meta.json"]) { try { Object.assign(META, JSON.parse(fs.readFileSync(path.join(SITE, "tools", f), "utf8"))); } catch (e) { } }

const urlOf = (page, l) => BASE + (l === "en" ? "/" : `/${l}/`) + (page === "index.html" ? "" : page);

// estrae un letterale oggetto JS che inizia dopo `marker`
function literal(src, marker) {
  const i = src.indexOf(marker);
  if (i < 0) return null;
  let j = src.indexOf("{", i), depth = 0, k = j, q = null;
  for (; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === "\\") { k++; continue; } if (c === q) q = null; continue; }
    if (c === "/" && src[k + 1] === "/") { k = src.indexOf("\n", k); continue; }
    if (c === "/" && src[k + 1] === "*") { k = src.indexOf("*/", k) + 1; continue; }
    if (c === '"' || c === "'" || c === "`") { q = c; continue; }
    if (c === "{") depth++;
    else if (c === "}") { depth--; if (depth === 0) break; }
  }
  return vm.runInNewContext("(" + src.slice(j, k + 1) + ")");
}

function rewriteUrl(v, l) {
  if (!v || /^(https?:|\/\/|\/|#|mailto:|tel:|data:|javascript:)/i.test(v)) return v;
  const m = v.match(/^([^?#]*)(.*)$/), p = m[1], rest = m[2];
  if (PAGES.includes(p) || p === "") return `/${l}/` + (p === "index.html" || p === "" ? "" : p) + rest;
  return "/" + p + rest;
}

function headLinks(doc, page, l) {
  doc.querySelectorAll('link[rel="canonical"], link[rel="alternate"][hreflang]').forEach(e => e.remove());
  const head = doc.head, title = doc.querySelector("title");
  const add = (attrs) => { const e = doc.createElement("link"); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); head.insertBefore(e, title.nextSibling); };
  add({ rel: "alternate", hreflang: "x-default", href: urlOf(page, "en") });
  [...ALL].reverse().forEach(x => add({ rel: "alternate", hreflang: x, href: urlOf(page, x) }));
  add({ rel: "canonical", href: urlOf(page, l) });
}

function setMeta(doc, sel, val) { const e = doc.querySelector(sel); if (e) e.setAttribute("content", val); }

for (const page of PAGES) {
  const file = path.join(SITE, page);
  const src = fs.readFileSync(file, "utf8");
  const isIndex = src.includes("var T = {");  // pagine con lo strumento di verifica (caffè, cacao, legno)
  const dict = isIndex ? literal(src, "var T = {") : literal(src, "GP.strings = ");
  const labels = isIndex ? literal(src, "var LABELS") : null;

  // pagina inglese alla radice: solo canonical + hreflang
  {
    let out = src.replace(/\n?<link rel="(canonical|alternate)"[^>]*>/g, (m, r) => (r === "alternate" && !/hreflang=/.test(m) ? m : ""));
    const links = [`<link rel="canonical" href="${urlOf(page, "en")}">`]
      .concat(ALL.map(x => `<link rel="alternate" hreflang="${x}" href="${urlOf(page, x)}">`))
      .concat([`<link rel="alternate" hreflang="x-default" href="${urlOf(page, "en")}">`]);
    out = out.replace(/(<\/title>)/, "$1\n" + links.join("\n"));
    out = out.replace(/(<meta property="og:url" content=")[^"]*(")/, `$1${urlOf(page, "en")}$2`);
    fs.writeFileSync(file, out);
  }

  for (const l of LANGS) {
    const { document } = parseHTML(fs.readFileSync(file, "utf8"));
    const d = dict[l] || {}, e = dict.en || {};
    const T = (k) => (d[k] != null ? d[k] : e[k]);
    document.documentElement.setAttribute("lang", l);
    if (isIndex) {
      document.querySelectorAll("[data-i18n]").forEach(el => { const v = d[el.getAttribute("data-i18n")]; if (v != null) el.innerHTML = v; });
      document.querySelectorAll("[data-ph]").forEach(el => { const v = d[el.getAttribute("data-ph")]; if (v != null) el.setAttribute("placeholder", v); });
      const sel = document.getElementById("langSel"); if (sel) sel.querySelectorAll("option").forEach(o => { if (o.getAttribute("value") === l) o.setAttribute("selected", ""); else o.removeAttribute("selected"); });
    } else {
      document.querySelectorAll("[data-t]").forEach(el => { const v = T(el.getAttribute("data-t")); if (typeof v === "string") el.textContent = v; });
      document.querySelectorAll("[data-th]").forEach(el => { const v = T(el.getAttribute("data-th")); if (typeof v === "string") el.innerHTML = v; });
      document.querySelectorAll("[data-tp]").forEach(el => { const v = T(el.getAttribute("data-tp")); if (typeof v === "string") el.setAttribute("placeholder", v); });
      const esc = (x) => String(x).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
      const inc = document.getElementById("inc"); if (inc && Array.isArray(T("inc"))) inc.innerHTML = T("inc").map(x => `<li>${esc(x)}</li>`).join("");
      const faq = document.getElementById("faq"); if (faq && Array.isArray(T("faq"))) faq.innerHTML = T("faq").map(q => `<dt>${esc(q[0])}</dt><dd>${esc(q[1])}</dd>`).join("");
      document.querySelectorAll("[data-tlh]").forEach(el => { const v = T(el.getAttribute("data-tlh")); if (Array.isArray(v)) el.innerHTML = v.map(x => `<li>${x}</li>`).join(""); });
      document.querySelectorAll("[data-tl]").forEach(el => { const v = T(el.getAttribute("data-tl")); if (Array.isArray(v)) el.innerHTML = v.map(x => `<li>${esc(x)}</li>`).join(""); });
      const ld = document.getElementById("ld-faq");
      if (ld && Array.isArray(T("faq"))) ld.textContent = JSON.stringify({ "@context": "https://schema.org", "@type": "FAQPage", mainEntity: T("faq").map(q => ({ "@type": "Question", name: q[0], acceptedAnswer: { "@type": "Answer", text: q[1] } })) });
    }
    // titolo e descrizione
    const [title, desc] = META[page][l];
    document.querySelector("title").textContent = title;
    setMeta(document, 'meta[name="description"]', desc);
    setMeta(document, 'meta[property="og:title"]', title);
    setMeta(document, 'meta[property="og:description"]', desc);
    setMeta(document, 'meta[name="twitter:title"]', title);
    setMeta(document, 'meta[name="twitter:description"]', desc);
    setMeta(document, 'meta[property="og:url"]', urlOf(page, l));
    if (document.querySelector('meta[property="og:locale"]')) setMeta(document, 'meta[property="og:locale"]', LOCALE[l]);
    else { const m = document.createElement("meta"); m.setAttribute("property", "og:locale"); m.setAttribute("content", LOCALE[l]); document.head.appendChild(m); }
    headLinks(document, page, l);
    // link specifici per lingua (es. data-href-de)
    document.querySelectorAll(`[data-href-${l}]`).forEach(el => el.setAttribute("href", el.getAttribute(`data-href-${l}`)));
    // indirizzi relativi → assoluti (la pagina sta in /xx/)
    document.querySelectorAll("[href]").forEach(el => el.setAttribute("href", rewriteUrl(el.getAttribute("href"), l)));
    document.querySelectorAll("[src]").forEach(el => el.setAttribute("src", rewriteUrl(el.getAttribute("src"), l)));
    // lingua fissa, prima di ogni altro script
    const fixed = document.createElement("script");
    fixed.textContent = `window.GP_FIXED_LANG=${JSON.stringify(l)};`;
    document.head.insertBefore(fixed, document.head.firstChild);
    const dir = path.join(SITE, l); fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, page), "<!DOCTYPE html>\n" + document.documentElement.outerHTML + "\n");
  }
  console.log(page, "ok", Object.keys(dict).join(","), labels ? "labels" : "");
}
