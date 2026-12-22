/* EUDRzy — validatore e convertitore GeoJSON per il sistema informativo EUDR (TRACES).
   Tutto avviene nel browser: il file non viene mai inviato a un server.
   Regole: "EUDR GeoJSON File Description" della Commissione europea (agg. 17/08/2026) e
   "API and UI Validation Rules" del sistema EUDR. */
(function () {
  var V = window.GPV = {};
  var ISO = null; // caricato da assets/iso-countries.json
  V.loadIso = function (base) {
    return fetch((base || "/") + "assets/iso-countries.json").then(function (r) { return r.json(); }).then(function (j) { ISO = j; ISO.set = {}; j.iso2.forEach(function (c) { ISO.set[c] = 1; }); });
  };

  var ALLOWED = ["Point", "MultiPoint", "Polygon", "MultiPolygon"];
  var PROPS = ["ProducerName", "ProducerCountry", "ProductionPlace", "Area"];
  var ALIAS = {
    producername: "ProducerName", producer: "ProducerName", farmer: "ProducerName", farmer_name: "ProducerName", produttore: "ProducerName", erzeuger: "ProducerName",
    producercountry: "ProducerCountry", country: "ProducerCountry", country_code: "ProducerCountry", iso2: "ProducerCountry", paese: "ProducerCountry", land: "ProducerCountry", pays: "ProducerCountry", pais: "ProducerCountry",
    productionplace: "ProductionPlace", production_place: "ProductionPlace", name: "ProductionPlace", plot: "ProductionPlace", plot_id: "ProductionPlace", plot_name: "ProductionPlace", farm: "ProductionPlace", farm_name: "ProductionPlace",
    area: "Area", area_ha: "Area", ha: "Area", hectares: "Area", size_ha: "Area"
  };
  var MAX_BYTES = 25 * 1024 * 1024;

  // ---------- lettura ----------
  function lineCol(txt, pos) { var l = 1, c = 1; for (var i = 0; i < pos && i < txt.length; i++) { if (txt[i] === "\n") { l++; c = 1; } else c++; } return [l, c]; }

  V.read = function (name, txt) {
    name = (name || "").toLowerCase(); txt = String(txt || "").replace(/^﻿/, "");
    var notes = [];
    if (/\.(pdf|docx?|xlsx?|zip|shp)$/.test(name)) return { fatal: { code: "format" } };
    if (name.endsWith(".kml") || /^\s*<\?xml|^\s*<kml/i.test(txt)) return { fc: kmlToFc(txt), notes: [{ code: "converted_kml" }] };
    if (name.endsWith(".csv") || (!/^\s*[\[{]/.test(txt) && /lat|lon/i.test(txt.split("\n")[0] || ""))) {
      var r = csvToFc(txt); if (r.fatal) return r; return { fc: r.fc, notes: [{ code: "converted_csv" }] };
    }
    var j;
    try { j = JSON.parse(txt); }
    catch (e) {
      var m = /position (\d+)/.exec(e.message), lc = m ? lineCol(txt, +m[1]) : null;
      var m2 = /line (\d+) column (\d+)/.exec(e.message); if (m2) lc = [+m2[1], +m2[2]];
      return { fatal: { code: "syntax", p: { pos: lc ? lc[0] + ":" + lc[1] : "?" } } };
    }
    if (j && j.type === "FeatureCollection" && Array.isArray(j.features)) return { fc: j, notes: notes };
    if (j && j.type === "Feature") { notes.push({ code: "wrapped" }); return { fc: { type: "FeatureCollection", features: [j] }, notes: notes }; }
    if (j && ALLOWED.concat(["LineString", "MultiLineString", "GeometryCollection"]).indexOf(j.type) >= 0) { notes.push({ code: "wrapped" }); return { fc: { type: "FeatureCollection", features: [{ type: "Feature", properties: {}, geometry: j }] }, notes: notes }; }
    if (Array.isArray(j) && j.length && j[0] && j[0].type === "Feature") { notes.push({ code: "wrapped" }); return { fc: { type: "FeatureCollection", features: j }, notes: notes }; }
    return { fatal: { code: "not_geojson" } };
  };

  function kmlToFc(txt) {
    var doc = new DOMParser().parseFromString(txt, "text/xml"), feats = [];
    Array.prototype.forEach.call(doc.getElementsByTagName("Placemark"), function (pm) {
      var nm = ((pm.getElementsByTagName("name")[0] || {}).textContent || "").trim();
      var coords = function (el) { return (el.textContent || "").trim().split(/\s+/).filter(Boolean).map(function (t) { var v = t.split(","); return [parseFloat(v[0]), parseFloat(v[1])]; }); };
      var polys = Array.prototype.map.call(pm.getElementsByTagName("Polygon"), function (pg) {
        var rings = [];
        Array.prototype.forEach.call(pg.getElementsByTagName("outerBoundaryIs"), function (o) { var c = o.getElementsByTagName("coordinates")[0]; if (c) rings.push(coords(c)); });
        Array.prototype.forEach.call(pg.getElementsByTagName("innerBoundaryIs"), function (o) { var c = o.getElementsByTagName("coordinates")[0]; if (c) rings.push(coords(c)); });
        if (!rings.length) { var c = pg.getElementsByTagName("coordinates")[0]; if (c) rings.push(coords(c)); }
        return rings;
      });
      var props = nm ? { ProductionPlace: nm } : {};
      if (polys.length) { feats.push({ type: "Feature", properties: props, geometry: polys.length === 1 ? { type: "Polygon", coordinates: polys[0] } : { type: "MultiPolygon", coordinates: polys } }); return; }
      var pts = Array.prototype.map.call(pm.getElementsByTagName("Point"), function (p) { var c = p.getElementsByTagName("coordinates")[0]; return c ? coords(c)[0] : null; }).filter(Boolean);
      if (pts.length) feats.push({ type: "Feature", properties: props, geometry: pts.length === 1 ? { type: "Point", coordinates: pts[0] } : { type: "MultiPoint", coordinates: pts } });
      var ls = pm.getElementsByTagName("LineString")[0];
      if (ls && !pts.length) { var c = ls.getElementsByTagName("coordinates")[0]; feats.push({ type: "Feature", properties: props, geometry: { type: "LineString", coordinates: c ? coords(c) : [] } }); }
    });
    return { type: "FeatureCollection", features: feats };
  }

  function csvToFc(txt) {
    var lines = txt.replace(/\r/g, "").split("\n").filter(function (l) { return l.trim(); });
    if (lines.length < 2) return { fatal: { code: "csv_empty" } };
    var sep = (lines[0].match(/;/g) || []).length > (lines[0].match(/,/g) || []).length ? ";" : (lines[0].indexOf("\t") >= 0 ? "\t" : ",");
    var h = lines[0].split(sep).map(function (x) { return x.trim().replace(/^"|"$/g, "").toLowerCase(); });
    var ix = function (n) { for (var i = 0; i < n.length; i++) { var k = h.indexOf(n[i]); if (k >= 0) return k; } return -1; };
    var iLat = ix(["lat", "latitude", "latitudine", "breite", "latitud", "y"]), iLng = ix(["lng", "lon", "long", "longitude", "longitudine", "länge", "longitud", "x"]);
    if (iLat < 0 || iLng < 0) return { fatal: { code: "csv_cols" } };
    var iName = ix(["productionplace", "plot_id", "plot", "name", "id", "ref", "nome", "nombre", "nom", "appezzamento", "parcela", "parcelle", "grundstück", "farm", "finca", "fazenda", "lote", "talhão", "talhao"]), iC = ix(["producercountry", "country", "paese", "land", "pays", "pais", "país", "iso2"]),
      iA = ix(["area", "area_ha", "ha", "hectares", "hectáreas", "hectareas", "superficie", "área"]), iP = ix(["producername", "producer", "farmer", "produttore", "productor", "produtor"]);
    var num = function (s) { s = (s || "").trim().replace(/^"|"$/g, ""); if (sep !== "," ) s = s.replace(",", "."); return s === "" ? NaN : Number(s); };
    var feats = lines.slice(1).map(function (l) {
      var v = l.split(sep), g = function (i) { return i >= 0 ? (v[i] || "").trim().replace(/^"|"$/g, "") : ""; };
      var p = {}; if (g(iName)) p.ProductionPlace = g(iName); if (g(iP)) p.ProducerName = g(iP); if (g(iC)) p.ProducerCountry = g(iC);
      var a = num(g(iA)); if (!isNaN(a)) p.Area = a;
      return { type: "Feature", properties: p, geometry: { type: "Point", coordinates: [num(g(iLng)), num(g(iLat))] } };
    });
    return { fc: { type: "FeatureCollection", features: feats } };
  }

  // ---------- geometria ----------
  var R = 6378137;
  function ringAreaM2(r) { // area sferica (come Turf), m²
    var s = 0, n = r.length; if (n < 3) return 0;
    for (var i = 0; i < n - 1; i++) { var a = r[i], b = r[i + 1]; s += (b[0] - a[0]) * Math.PI / 180 * (2 + Math.sin(a[1] * Math.PI / 180) + Math.sin(b[1] * Math.PI / 180)); }
    return Math.abs(s * R * R / 2);
  }
  function segX(p1, p2, p3, p4) {
    var d = function (a, b, c) { return (c[0] - a[0]) * (b[1] - a[1]) - (b[0] - a[0]) * (c[1] - a[1]); };
    var d1 = d(p3, p4, p1), d2 = d(p3, p4, p2), d3 = d(p1, p2, p3), d4 = d(p1, p2, p4);
    return ((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0));
  }
  function selfIntersects(r) { // anello chiuso
    var n = r.length - 1; if (n > 3000) return null;
    for (var i = 0; i < n; i++) for (var j = i + 2; j < n; j++) {
      if (i === 0 && j === n - 1) continue;
      if (segX(r[i], r[i + 1], r[j], r[j + 1])) return [r[i][0], r[i][1]];
    }
    return false;
  }
  function decimals(x) { var s = String(x); if (s.indexOf("e") >= 0) return 10; var i = s.indexOf("."); return i < 0 ? 0 : s.length - i - 1; }
  var r6 = function (x) { return Math.round(x * 1e6) / 1e6; };

  // ---------- validazione ----------
  // restituisce { fc: copia corretta, issues: [{f, sev, code, p, fixed}], stats }
  V.validate = function (fcIn, bytes, notes) {
    var fc = JSON.parse(JSON.stringify(fcIn)), issues = [];
    var add = function (f, sev, code, p, fixed) { issues.push({ f: f, sev: sev, code: code, p: p || {}, fixed: !!fixed }); };
    (notes || []).forEach(function (n) { add(-1, "info", n.code, n.p, true); });
    if (bytes > MAX_BYTES) add(-1, "error", "too_big", { mb: (bytes / 1048576).toFixed(1) });
    else if (bytes > 20 * 1048576) add(-1, "warn", "near_limit", { mb: (bytes / 1048576).toFixed(1) });
    if (!fc.features.length) add(-1, "error", "empty");
    var lowPrec = 0, rounded = 0, seen = {};
    var out = [];
    fc.features.forEach(function (ft, i) {
      if (!ft || typeof ft !== "object") { add(i, "error", "no_feature"); return; }
      if (ft.type !== "Feature") { ft.type = "Feature"; add(i, "info", "feature_type", {}, true); }
      var pr = ft.properties && typeof ft.properties === "object" ? ft.properties : (ft.properties = {});
      // proprietà: nomi, maiuscole, tipi
      Object.keys(pr).forEach(function (k) {
        if (PROPS.indexOf(k) >= 0) return;
        var t = ALIAS[k.toLowerCase()];
        if (t && pr[t] == null) { pr[t] = pr[k]; delete pr[k]; add(i, "warn", "prop_name", { from: k, to: t }, true); }
      });
      if (pr.Area != null && typeof pr.Area !== "number") {
        var a = Number(String(pr.Area).replace(",", "."));
        if (!isNaN(a) && String(pr.Area).trim() !== "") { pr.Area = a; add(i, "error", "area_string", {}, true); }
        else { add(i, "error", "area_invalid", { v: String(pr.Area) }); }
      }
      if (pr.ProducerCountry != null) {
        var c = String(pr.ProducerCountry).trim(), cu = c.toUpperCase();
        if (ISO && ISO.set[cu]) { if (c !== cu) { pr.ProducerCountry = cu; add(i, "info", "country_case", { c: cu }, true); } }
        else if (ISO && ISO.a3[cu]) { pr.ProducerCountry = ISO.a3[cu]; add(i, "error", "country_iso3", { from: c, to: ISO.a3[cu] }, true); }
        else if (ISO && ISO.names[c.toLowerCase()]) { pr.ProducerCountry = ISO.names[c.toLowerCase()]; add(i, "error", "country_name", { from: c, to: pr.ProducerCountry }, true); }
        else add(i, "error", "country_invalid", { c: c });
      } else add(i, "warn", "no_country");
      if (pr.ProductionPlace == null || String(pr.ProductionPlace).trim() === "") add(i, "info", "no_place");

      var g = ft.geometry;
      if (!g || typeof g !== "object") { add(i, "error", "no_geom"); return; }
      // tipo di geometria
      var tfix = { point: "Point", multipoint: "MultiPoint", polygon: "Polygon", multipolygon: "MultiPolygon" }[String(g.type).toLowerCase()];
      if (tfix && tfix !== g.type) { add(i, "error", "type_case", { from: g.type, to: tfix }, true); g.type = tfix; }
      if (g.type === "LineString" || g.type === "MultiLineString") { add(i, "error", "line"); return; }
      if (g.type === "GeometryCollection") { add(i, "error", "collection"); return; }
      if (ALLOWED.indexOf(g.type) < 0) { add(i, "error", "bad_type", { t: String(g.type) }); return; }
      if (!Array.isArray(g.coordinates)) { add(i, "error", "no_coords"); return; }

      // posizioni: numeri, intervallo, ordine, decimali
      var swapped = false, bad = false, projected = false, strC = false, strOk = true;
      var fixPos = function (p) {
        if (!Array.isArray(p) || p.length < 2) { bad = true; return p; }
        var x = Number(p[0]), y = Number(p[1]);
        if (typeof p[0] !== "number" || typeof p[1] !== "number") { strC = true; if (isNaN(x) || isNaN(y)) strOk = false; }
        if (isNaN(x) || isNaN(y)) { bad = true; return p; }
        if (decimals(x) < 6 && decimals(y) < 6) lowPrec++;
        if (decimals(x) > 6 || decimals(y) > 6) rounded++;
        return [r6(x), r6(y)];
      };
      var walk = function (c, depth) { return depth === 0 ? fixPos(c) : (Array.isArray(c) ? c.map(function (x) { return walk(x, depth - 1); }) : (bad = true, c)); };
      var depth = { Point: 0, MultiPoint: 1, Polygon: 2, MultiPolygon: 3 }[g.type];
      g.coordinates = walk(g.coordinates, depth);
      if (strC) add(i, "error", "coord_string", {}, strOk);
      if (bad) { add(i, "error", "bad_coords"); return; }
      var all = []; (function flat(c, d) { if (d === 0) all.push(c); else c.forEach(function (x) { flat(x, d - 1); }); })(g.coordinates, depth);
      var out1 = all.some(function (p) { return Math.abs(p[0]) > 180 || Math.abs(p[1]) > 90; });
      if (out1) {
        var canSwap = all.every(function (p) { return Math.abs(p[1]) <= 180 && Math.abs(p[0]) <= 90; });
        if (all.some(function (p) { return Math.abs(p[0]) > 1000 || Math.abs(p[1]) > 1000; })) projected = true;
        if (projected) { add(i, "error", "projected"); return; }
        if (canSwap) { swapped = true; g.coordinates = walk2swap(g.coordinates, depth); add(i, "error", "swapped", {}, true); }
        else { add(i, "error", "range"); return; }
      }

      // posizione rispetto al paese dichiarato: inversione lat/lon o paese sbagliato
      var cc = pr.ProducerCountry, bx = ISO && ISO.bbox && cc ? ISO.bbox[cc] : null;
      if (bx && !swapped) {
        var inB = function (p) { return p[0] >= bx[0] - 0.5 && p[0] <= bx[2] + 0.5 && p[1] >= bx[1] - 0.5 && p[1] <= bx[3] + 0.5; };
        var pts = []; (function flat(c, d) { if (d === 0) pts.push(c); else c.forEach(function (x) { flat(x, d - 1); }); })(g.coordinates, depth);
        if (!pts.some(inB)) {
          if (pts.every(function (p) { return inB([p[1], p[0]]); })) { g.coordinates = walk2swap(g.coordinates, depth); add(i, "error", "swapped", {}, true); }
          else add(i, "warn", "outside_country", { c: cc });
        }
      }

      // forme
      if (g.type === "MultiPoint" && g.coordinates.length === 1) { g.type = "Point"; g.coordinates = g.coordinates[0]; add(i, "info", "single_multi", {}, true); }
      if (g.type === "MultiPolygon" && g.coordinates.length === 1) { g.type = "Polygon"; g.coordinates = g.coordinates[0]; add(i, "info", "single_multi", {}, true); }
      var polys = g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : [];
      var areaHa = 0;
      polys.forEach(function (rings) {
        if (!rings.length) { add(i, "error", "few_points"); return; }
        if (rings.length > 1) add(i, "error", "holes", { n: rings.length - 1 });
        rings.forEach(function (r, ri) {
          // doppioni consecutivi (anche dopo l'arrotondamento a 6 decimali)
          var clean = r.filter(function (p, k) { return k === 0 || p[0] !== r[k - 1][0] || p[1] !== r[k - 1][1]; });
          if (clean.length !== r.length) add(i, "warn", "dup_points", { n: r.length - clean.length }, true);
          var f0 = clean[0], fl = clean[clean.length - 1];
          if (clean.length && (f0[0] !== fl[0] || f0[1] !== fl[1])) { clean.push([f0[0], f0[1]]); add(i, "error", "open_ring", {}, true); }
          rings[ri] = clean;
          if (clean.length < 4) { add(i, "error", "few_points"); return; }
          var sx = selfIntersects(clean);
          if (sx) { add(i, "error", "self_intersect", { at: sx[1].toFixed(5) + ", " + sx[0].toFixed(5) }); return; }
          if (sx === null) add(i, "info", "too_many_vertices");
          var am = ringAreaM2(clean);
          if (am < 1) { add(i, "error", "straight"); return; }
          if (ri === 0) areaHa += am / 10000;
        });
      });
      if (polys.length) {
        if (typeof pr.Area === "number" && areaHa > 0 && Math.abs(pr.Area - areaHa) / areaHa > 0.25) add(i, "warn", "area_mismatch", { decl: pr.Area, calc: areaHa.toFixed(2) });
      } else {
        // punti: oltre 4 ha serve il poligono (art. 2(28) EUDR)
        if (typeof pr.Area === "number" && pr.Area > 4) add(i, "error", "point_gt4", { a: pr.Area });
        else if (pr.Area == null) add(i, "info", "point_noarea");
      }
      var key = JSON.stringify(g.coordinates);
      if (seen[key] != null) add(i, "warn", "dup_feature", { other: seen[key] + 1 }); else seen[key] = i;
      ft._area = areaHa;
      out.push(i);
    });
    if (rounded) add(-1, "info", "rounded", { n: rounded }, true);
    if (lowPrec) add(-1, "warn", "low_precision", { n: lowPrec });
    var errors = issues.filter(function (x) { return x.sev === "error" && !x.fixed; }).length;
    var fixed = issues.filter(function (x) { return x.fixed && x.sev !== "info"; }).length;
    var clean = { type: "FeatureCollection", features: fc.features.map(function (f) { if (!f || typeof f !== "object") return f; var c = { type: "Feature", properties: f.properties || {}, geometry: f.geometry }; return c; }) };
    var outBytes = new Blob([JSON.stringify(clean)]).size;
    return { fc: clean, issues: issues, stats: { features: fc.features.length, errors: errors, warns: issues.filter(function (x) { return x.sev === "warn" && !x.fixed; }).length, fixed: fixed, bytes: bytes, outBytes: outBytes } };
  };
  function walk2swap(c, d) { return d === 0 ? [c[1], c[0]] : c.map(function (x) { return walk2swap(x, d - 1); }); }

  // file d'esempio con errori tipici
  V.example = function () {
    return JSON.stringify({ type: "FeatureCollection", features: [
      { type: "Feature", properties: { productionplace: "Finca La Esperanza", ProducerCountry: "COL", Area: "12.5" },
        geometry: { type: "polygon", coordinates: [[[-75.681234, 4.531234], [-75.678101, 4.531190], [-75.678055, 4.528012], [-75.681301, 4.528044]]] } },
      { type: "Feature", properties: { ProductionPlace: "Sidama 07", ProducerCountry: "et", Area: 6 },
        geometry: { type: "Point", coordinates: [38.4167, 6.7333] } },
      { type: "Feature", properties: { ProductionPlace: "Fazenda Boa Vista", ProducerCountry: "BR", Area: 24 },
        geometry: { type: "Polygon", coordinates: [[[-45.433, -21.552], [-45.421, -21.540], [-45.421, -21.552], [-45.433, -21.540], [-45.433, -21.552]]] } },
      { type: "Feature", properties: { ProductionPlace: "Copán 12", ProducerCountry: "Honduras" },
        geometry: { type: "Point", coordinates: [14.762451234, -88.778912345] } },
      { type: "Feature", properties: { ProductionPlace: "Dak Lak track" , ProducerCountry: "VN" },
        geometry: { type: "LineString", coordinates: [[108.05, 12.66], [108.06, 12.67]] } }
    ] }, null, 1);
  };
})();
