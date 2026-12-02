/* Pagina del validatore GeoJSON EUDR: interfaccia. La logica dei controlli è in geojson-tool.js. */
(function () {
  var $ = function (id) { return document.getElementById(id); }, esc = GP.esc, t = GP.t;
  var state = { name: "", fc: null, res: null }, gmap = null;

  function msg(code, p) {
    var m = (GP.strings[GP.lang] && GP.strings[GP.lang].m) || {}, e = GP.strings.en.m;
    var s = m[code] || e[code] || code;
    Object.keys(p || {}).forEach(function (k) { s = s.split("%" + k).join(String(p[k])); });
    return s;
  }
  function size(b) { return b > 1048576 ? (b / 1048576).toFixed(1) + " MB" : (b / 1024).toFixed(1) + " KB"; }
  function lists() {
    document.querySelectorAll("[data-tl]").forEach(function (ul) { var v = t(ul.getAttribute("data-tl")); if (Array.isArray(v)) ul.innerHTML = v.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join(""); });
    var f = $("faq"), q = t("faq"); if (f && Array.isArray(q)) f.innerHTML = q.map(function (x) { return "<dt>" + esc(x[0]) + "</dt><dd>" + esc(x[1]) + "</dd>"; }).join("");
  }

  function run(name, text) {
    var bytes = new Blob([text]).size;
    var r = GPV.read(name, text);
    $("res").classList.remove("hide");
    if (r.fatal) {
      state.res = null;
      $("verdict").innerHTML = '<div class="notice err"><b>' + esc(msg(r.fatal.code, r.fatal.p)) + "</b></div>";
      ["kF", "kE", "kW", "kX"].forEach(function (k) { $(k).textContent = k === "kE" ? 1 : 0; });
      $("list").innerHTML = ""; $("sizeLine").textContent = ""; $("btnDl").disabled = true; $("btnTo").classList.add("hide");
      draw(null); return;
    }
    var res = GPV.validate(r.fc, bytes, r.notes); state.res = res; state.name = name || "eudr-plots";
    var s = res.stats;
    $("kF").textContent = s.features; $("kE").textContent = s.errors; $("kW").textContent = s.warns; $("kX").textContent = s.fixed;
    $("verdict").innerHTML = s.errors ? '<div class="notice err"><b>' + esc(t("problems").replace("%n", s.errors)) + "</b></div>"
      : '<div class="notice ok"><b>' + esc(t("ready")) + "</b></div>";
    $("sizeLine").textContent = t("size").replace("%a", size(s.bytes)).replace("%b", size(s.outBytes));
    $("btnDl").disabled = false; $("btnTo").classList.remove("hide");
    // dettagli raggruppati per appezzamento
    var groups = {}; res.issues.forEach(function (x) { (groups[x.f] = groups[x.f] || []).push(x); });
    var order = { error: 0, warn: 1, info: 2 };
    var html = Object.keys(groups).sort(function (a, b) { return a - b; }).map(function (k) {
      var f = +k, ft = f >= 0 ? res.fc.features[f] : null, pr = ft && ft.properties || {};
      var title = f < 0 ? t("file_level") : t("plot") + " " + (f + 1) + (pr.ProductionPlace ? " · " + pr.ProductionPlace : "");
      var items = groups[k].sort(function (a, b) { return order[a.sev] - order[b.sev]; }).map(function (x) {
        return '<li><span class="sev ' + x.sev + '">' + esc(t("sev_" + x.sev)) + "</span><span>" + esc(msg(x.code, x.p)) +
          (x.fixed && x.sev !== "info" ? ' <span class="fx">' + esc(t("fixed")) + "</span>" : "") + "</span></li>";
      }).join("");
      return '<div class="grp"><h4>' + esc(title) + '</h4><ul class="iss">' + items + "</ul></div>";
    }).join("");
    $("list").innerHTML = html;
    draw(res);
    $("res").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function centroid(g) {
    var pts = []; (function flat(c) { if (typeof c[0] === "number") pts.push(c); else c.forEach(flat); })(g.type === "Polygon" ? g.coordinates[0] : g.type === "MultiPolygon" ? g.coordinates[0][0] : g.coordinates);
    var x = 0, y = 0; pts.forEach(function (p) { x += p[0]; y += p[1]; }); return [y / pts.length, x / pts.length];
  }
  function draw(res) {
    if (!window.L) return;
    if (!gmap) gmap = GP.map("gmap");
    if (!res) { gmap.draw([]); return; }
    var bad = {}; res.issues.forEach(function (x) { if (x.sev === "error" && !x.fixed && x.f >= 0) bad[x.f] = 1; });
    var items = [];
    res.fc.features.forEach(function (f, i) {
      var g = f && f.geometry; if (!g || ["Point", "MultiPoint", "Polygon", "MultiPolygon"].indexOf(g.type) < 0) return;
      try {
        var c = centroid(g); if (isNaN(c[0]) || Math.abs(c[0]) > 90 || Math.abs(c[1]) > 180) return;
        items.push({ geometry: g.type === "Point" ? null : g, lat: c[0], lng: c[1], verdict: bad[i] ? "A_RISCHIO" : "OK", label: String(i + 1) });
      } catch (e) { }
    });
    gmap.draw(items);
  }

  function readFile(f) {
    var rd = new FileReader();
    rd.onload = function () { $("paste").value = String(rd.result).length < 200000 ? String(rd.result) : ""; run(f.name, String(rd.result)); };
    rd.readAsText(f);
  }

  GPV.loadIso((location.pathname.split("/").length > 2 ? "/" : "/")).catch(function () { });
  $("fileIn").addEventListener("change", function (e) { var f = e.target.files && e.target.files[0]; if (f) readFile(f); e.target.value = ""; });
  var dz = $("drop");
  ["dragenter", "dragover"].forEach(function (ev) { dz.addEventListener(ev, function (e) { e.preventDefault(); dz.classList.add("on"); }); });
  ["dragleave", "drop"].forEach(function (ev) { dz.addEventListener(ev, function (e) { e.preventDefault(); dz.classList.remove("on"); }); });
  dz.addEventListener("drop", function (e) { var f = e.dataTransfer.files && e.dataTransfer.files[0]; if (f) readFile(f); });
  $("btnCheck").onclick = function () { var v = $("paste").value.trim(); if (v) run("pasted.geojson", v); };
  $("btnEx").onclick = function () { var v = GPV.example(); $("paste").value = v; run("example.geojson", v); };
  $("btnDl").onclick = function () {
    if (!state.res) return;
    var base = state.name.replace(/\.(geojson|json|kml|csv|txt)$/i, "");
    var b = new Blob([JSON.stringify(state.res.fc)], { type: "application/geo+json" }), a = document.createElement("a");
    a.href = URL.createObjectURL(b); a.download = base + "-traces.geojson"; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  };
  $("btnTo").onclick = function (e) {
    if (!state.res) return;
    var ok = state.res.fc.features.filter(function (f) { return f && f.geometry && ["Point", "MultiPoint", "Polygon", "MultiPolygon"].indexOf(f.geometry.type) >= 0; });
    try { sessionStorage.setItem("gp_import", JSON.stringify({ type: "FeatureCollection", features: ok.slice(0, 200) })); } catch (err) { }
    e.preventDefault(); location.href = GP.url("index.html#choose");
  };
  GP.onLang = function () { GP.nav(); GP.applyI18n(); lists(); if (state.res) run(state.name, $("paste").value); };
  GP.nav(); GP.applyI18n(); lists();
})();
