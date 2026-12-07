/* EUDRzy — tabelle vere (CSV o Excel) -> GeoJSON per il validatore TRACES.
   I file che arrivano dai fornitori raramente hanno solo «lat,lon» nella prima riga. Qui si gestiscono:
   - righe di titolo sopra l'intestazione (modelli Excel) e separatori , ; o tabulazione, campi tra virgolette;
   - nomi di colonna lunghi o in altre lingue («Latitude (in decimal degrees)», «Latitud», «Breite»…);
   - una sola colonna con le due coordinate («GPS», «Coordinates»: "4.53, -75.68");
   - una colonna con il poligono come elenco di coordinate o come WKT («POLYGON ((lon lat, …))»);
   - esportazioni «larghe» con più appezzamenti per riga (es. «Coffee plot GPS (1)», «… (2)», «Cocoa plot polygon (1)»).
   GPTables.toFc(testo) -> {fc, notes} oppure null se nella tabella non ci sono coordinate riconoscibili. */
(function () {
  var X = window.GPTables = {};

  function parse(txt) {
    txt = String(txt || "").replace(/^﻿/, "").replace(/\r\n?/g, "\n");
    var first = txt.split("\n").slice(0, 15).join("\n");
    var cnt = function (c) { var n = 0, q = false; for (var i = 0; i < first.length; i++) { var ch = first[i]; if (ch === '"') q = !q; else if (!q && ch === c) n++; } return n; };
    var sep = [["\t", cnt("\t")], [";", cnt(";")], [",", cnt(",")]].sort(function (a, b) { return b[1] - a[1]; })[0][0];
    var rows = [], row = [], cell = "", q = false;
    for (var i = 0; i < txt.length; i++) {
      var ch = txt[i];
      if (q) { if (ch === '"') { if (txt[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += ch; continue; }
      if (ch === '"' && cell === "") { q = true; continue; }
      if (ch === sep) { row.push(cell.trim()); cell = ""; continue; }
      if (ch === "\n") { row.push(cell.trim()); rows.push(row); row = []; cell = ""; continue; }
      cell += ch;
    }
    if (cell !== "" || row.length) { row.push(cell.trim()); rows.push(row); }
    return { rows: rows.filter(function (r) { return r.some(function (c) { return c !== ""; }); }), sep: sep };
  }
  X.parse = parse;

  var RE = {
    lat: /^(lat|latitude|latitud|latitudine|breite|breitengrad|szeroko|y)\b|latitud|latitude|breitengrad/i,
    lon: /^(lon|lng|long|longitude|longitud|longitudine|länge|laenge|x)\b|longitud|longitude|längengrad|laengengrad/i,
    both: /gps|coord|geoloc|ubicaci|localiza|location|position|punto|point/i,
    poly: /polygon|pol[ií]gono|poligono|wkt|geometr|boundary|perimet/i,
    name: /production ?place|plot.*(name|nombre)|nombre|^name$|\bname\b|nome|parcela|parcelle|appezzamento|grundst|lote|finca|farm name|plot unit id|plot id|plot_id|^plot$|^id$/i,
    id: /\bid\b|code|c[oó]digo|codice/i,
    area: /area|superficie|fl[äa]che|surface|hect|^ha$|\(ha\)/i,
    country: /country|pa[ií]s|paese|land\b|pays|kraj|iso2/i,
    producer: /producer|farmer|productor|produttore|erzeuger|first name|last name|member/i
  };
  function num(s) {
    s = String(s == null ? "" : s).trim().replace(/\s*(ha|has|hectares?|hect[aá]reas?)\.?$/i, "");
    if (/^-?\d+,\d+$/.test(s)) s = s.replace(",", ".");
    if (!/^[-+]?\d+(\.\d+)?$/.test(s)) return NaN;
    return Number(s);
  }
  function nums(s) { return (String(s || "").match(/[-+]?\d+(?:\.\d+)?/g) || []).map(Number); }
  function pairsToRing(v) {
    var pts = []; for (var i = 0; i + 1 < v.length; i += 2) pts.push([v[i], v[i + 1]]);
    if (!pts.length) return null;
    var lonFirst = pts.some(function (p) { return Math.abs(p[0]) > 90; });
    return pts.map(function (p) { return lonFirst ? [p[0], p[1]] : [p[1], p[0]]; });
  }
  function geomFrom(cell, kind) {
    var s = String(cell || "").trim(); if (!s || s === "-" ) return null;
    if (/^\s*(multi)?polygon\s*\(/i.test(s) || /^\s*point\s*\(/i.test(s)) {                 // WKT: lon lat
      var v = nums(s), pts = []; for (var i = 0; i + 1 < v.length; i += 2) pts.push([v[i], v[i + 1]]);
      if (/^\s*point/i.test(s)) return pts.length ? { type: "Point", coordinates: pts[0] } : null;
      return pts.length >= 3 ? { type: "Polygon", coordinates: [pts] } : null;
    }
    if (/^\s*[\[{]/.test(s)) { try { var j = JSON.parse(s); if (j && j.type) return j.geometry || j; } catch (e) { } }
    var v2 = nums(s);
    if (kind === "poly" && v2.length >= 6) { var ring = pairsToRing(v2); return ring && ring.length >= 3 ? { type: "Polygon", coordinates: [ring] } : null; }
    if (v2.length === 2) { var r2 = pairsToRing(v2); return { type: "Point", coordinates: r2[0] }; }
    if (v2.length >= 6) { var ring2 = pairsToRing(v2); return { type: "Polygon", coordinates: [ring2] }; }
    return null;
  }

  X.toFc = function (txt) {
    var P = parse(txt), rows = P.rows; if (rows.length < 2) return null;
    // riga d'intestazione: la prima (entro 15) con una colonna di coordinate riconoscibile
    var hi = -1;
    for (var r = 0; r < Math.min(rows.length, 15) && hi < 0; r++) {
      var h = rows[r].map(function (c) { return c.toLowerCase(); });
      var hasLat = h.some(function (c) { return RE.lat.test(c); }), hasLon = h.some(function (c) { return RE.lon.test(c); });
      if ((hasLat && hasLon) || h.some(function (c) { return c.length < 60 && (RE.both.test(c) || RE.poly.test(c)) && !RE.area.test(c); })) hi = r;
    }
    if (hi < 0) return null;
    var H = rows[hi], data = rows.slice(hi + 1), groups = {}, notes = [{ code: "converted_csv" }];
    // gruppi di colonne: «… (1)», «… (2)», prefisso coffee/cocoa; senza suffisso = gruppo della riga
    H.forEach(function (raw, ci) {
      var c = String(raw || "").toLowerCase().replace(/\s+/g, " ").trim(); if (!c) return;
      var m = /\((\d+)\)\s*$/.exec(c), g = m ? m[1] : "";
      var crop = /^(coffee|cocoa|cacao|caf[eé]|kakao|rubber|wood|timber|soy|palm|cattle)\b/.exec(c);
      var key = (crop ? crop[1] + " " : "") + (g ? "#" + g : (/plot|parcel|lote|appezz|grundst/.test(c) ? "plot" : "row"));
      var G = groups[key] = groups[key] || {};
      var role = /first ?name|last ?name|surname|apellido|cognome|vorname|nachname|member card/.test(c) ? "producer" : RE.poly.test(c) ? "poly" : RE.lat.test(c) && !RE.lon.test(c) ? "lat" : RE.lon.test(c) ? "lon" :
        (RE.both.test(c) && !/note|accur|precis|altitud|alti/.test(c)) ? "both" : RE.area.test(c) ? "area" :
        RE.country.test(c) ? "country" : RE.name.test(c) ? "name" : RE.id.test(c) ? "id" : RE.producer.test(c) ? "producer" : null;
      if (role && G[role] == null) G[role] = ci;
      if (role === "producer") { (G.producers = G.producers || []).push(ci); }
    });
    // gruppi senza coordinate e senza numero (es. «Plot Unit ID» accanto a «Latitude») confluiscono nella riga
    var hasGeo = function (G) { return G.poly != null || G.both != null || (G.lat != null && G.lon != null); };
    Object.keys(groups).forEach(function (k) {
      if (k === "row" || /#/.test(k) || hasGeo(groups[k])) return;
      var R = groups.row = groups.row || {};
      Object.keys(groups[k]).forEach(function (role) { if (role === "producers") R.producers = (R.producers || []).concat(groups[k].producers); else if (R[role] == null) R[role] = groups[k][role]; });
      delete groups[k];
    });
    var keys = Object.keys(groups), geoKeys = keys.filter(function (k) { var G = groups[k]; return G.poly != null || G.both != null || (G.lat != null && G.lon != null); });
    if (!geoKeys.length) return null;
    var rowG = groups.row || {}, plotKeys = geoKeys.filter(function (k) { return k !== "row"; });
    var feats = [];
    data.forEach(function (rw, ri) {
      var get = function (G, k) { return G[k] != null ? (rw[G[k]] || "").trim() : ""; };
      var made = 0;
      function add(G, label) {
        var g = null;
        if (G.poly != null) g = geomFrom(get(G, "poly"), "poly");
        if (!g && G.lat != null && G.lon != null) { var la = num(get(G, "lat")), lo = num(get(G, "lon")); if (!isNaN(la) && !isNaN(lo)) g = { type: "Point", coordinates: [lo, la] }; }
        if (!g && G.both != null) g = geomFrom(get(G, "both"), "point");
        if (!g) return;
        var pr = {}, nm = get(G, "name") || get(rowG, "name") || get(G, "id") || label, a = num(get(G, "area"));
        if (nm && nm !== "-") pr.ProductionPlace = nm;
        var who = (rowG.producers || []).slice(0, 2).map(function (i) { return (rw[i] || "").trim(); }).filter(Boolean).join(" ");
        if (who) pr.ProducerName = who;
        var cc = get(G, "country") || get(rowG, "country"); if (cc && cc !== "-") pr.ProducerCountry = cc;
        if (!isNaN(a)) pr.Area = a;
        feats.push({ type: "Feature", properties: pr, geometry: g }); made++;
      }
      plotKeys.forEach(function (k) { add(groups[k], ""); });
      if (!made && groups.row) add(groups.row, "Row " + (ri + hi + 2));     // es. «Farm GPS» se mancano gli appezzamenti
    });
    if (hi > 0) notes.push({ code: "header_row", p: { n: hi + 1 } });
    return { fc: { type: "FeatureCollection", features: feats }, notes: notes };
  };
})();
