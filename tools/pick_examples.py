"""Sceglie appezzamenti reali di esempio per le pagine cacao e legno e li fa verificare dal motore EUDRzy.

Fonti (entrambe CC BY 4.0):
- cacao: Sample Earth — Tree Crop Reference Dataset (Colombia, Ghana), Alliance Bioversity International–CIAT,
  https://source.coop/alliance-bioversity-international-ciat/sample-earth-2026-co-gh  (poligoni con land_cover_id = 1 «Cocoa», Ghana)
- legno: Planted Forest Timber Data (PFTD), poligoni di piantagioni da legno per specie, derivati dallo
  Spatial Database of Planted Trees del WRI, https://zenodo.org/records/16949245  (Tectona grandis = teak)

Gira su GitHub Actions (.github/workflows/esempi-dati.yml), dove la rete è libera.
Scrive tools/examples/cocoa.json e tools/examples/wood.json con geometria, area, esito del motore e la scelta per
la mappa in alto (3 appezzamenti vicini: ok, a rischio, non foresta) e per «Carica esempio» (5 appezzamenti).
"""
import json, math, os, random, subprocess, sys, time, zipfile
from datetime import date

import geopandas as gpd
import requests
from shapely.geometry import mapping, Polygon, MultiPolygon

API = os.getenv("API", "https://geo-engine-eu.onrender.com")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples")
os.makedirs(OUT, exist_ok=True)
random.seed(42)
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def download(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    log("scarico", url)
    subprocess.run(["curl", "-sSL", "--retry", "3", "-o", path, url], check=True)
    log("  ", os.path.getsize(path) // 1024, "kB")
    return path


def clean(geom):
    """Poligono singolo (il più grande), semplificato, coordinate a 6 decimali, al massimo ~80 vertici."""
    if isinstance(geom, MultiPolygon):
        geom = max(geom.geoms, key=lambda g: g.area)
    if not isinstance(geom, Polygon):
        return None
    tol = 0.000005
    g = geom
    while len(g.exterior.coords) > 80 and tol < 0.001:
        g = geom.simplify(tol, preserve_topology=True)
        tol *= 2
    ring = [[round(x, 6), round(y, 6)] for x, y in g.exterior.coords]
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    return {"type": "Polygon", "coordinates": [ring]}


def candidates(gdf, n, lo, hi):
    gdf = gdf[gdf.geometry.notna()].copy()
    gdf = gdf.to_crs(4326)
    gdf["ha"] = gdf.to_crs(6933).geometry.area / 10000.0
    gdf = gdf[(gdf["ha"] >= lo) & (gdf["ha"] <= hi)]
    log("  candidati con area", lo, "-", hi, "ha:", len(gdf))
    if len(gdf) > n:
        gdf = gdf.sample(n, random_state=42)
    out = []
    for i, row in enumerate(gdf.itertuples()):
        g = clean(row.geometry)
        if not g:
            continue
        c = row.geometry.representative_point()
        out.append({"geometry": g, "lat": round(c.y, 6), "lng": round(c.x, 6), "area_ha": round(float(row.ha), 2)})
    return out


def wake():
    for i in range(10):
        try:
            if requests.get(API + "/health", timeout=60).ok:
                return
        except Exception:
            pass
        time.sleep(20)


def check(plots, country):
    wake()
    res = {}
    for i in range(0, len(plots), 20):
        batch = plots[i:i + 20]
        body = {"plots": [{"plot_id": p["id"], "origine": country, "lat": p["lat"], "lng": p["lng"],
                           "area_ha": p["area_ha"], "geometry": p["geometry"]} for p in batch], "version": "v2", "lang": "en"}
        for attempt in range(4):
            try:
                r = requests.post(API + "/check", json=body, timeout=300)
                r.raise_for_status()
                for x in r.json()["results"]:
                    res[x["plot_id"]] = x
                break
            except Exception as e:
                log("  errore /check, riprovo:", e)
                time.sleep(30)
    for p in plots:
        x = res.get(p["id"], {})
        v = x.get("verdict", "")
        p["verdict"] = {"OK": "ok", "A_RISCHIO": "risk", "OK_NO_FOREST_2020": "nofor"}.get(v, "other")
        p["engine_verdict"] = v
        p["confidence"] = x.get("confidence")
    return plots


def dist(a, b):
    return math.hypot(a["lat"] - b["lat"], (a["lng"] - b["lng"]) * math.cos(math.radians(a["lat"])))


def choose(plots):
    by = {k: [p for p in plots if p["verdict"] == k] for k in ("ok", "risk", "nofor")}
    log("  esiti:", {k: len(v) for k, v in by.items()}, "altri:", sum(1 for p in plots if p["verdict"] == "other"))
    best = None
    anchors = by["risk"] or by["ok"]
    for a in anchors:
        others = []
        for k in ("ok", "nofor", "risk"):
            if k == a["verdict"]:
                continue
            pool = [p for p in by[k] if p is not a]
            if pool:
                others.append(min(pool, key=lambda p: dist(a, p)))
        trio = [a] + others
        while len(trio) < 3:
            pool = [p for p in plots if p not in trio and p["verdict"] != "other"]
            if not pool:
                break
            trio.append(min(pool, key=lambda p: dist(a, p)))
        spread = max(dist(x, y) for x in trio for y in trio)
        if best is None or spread < best[0]:
            best = (spread, trio)
    hero = best[1] if best else []
    order = {"ok": 0, "risk": 1, "nofor": 2}
    hero.sort(key=lambda p: order.get(p["verdict"], 3))
    rest = [p for p in plots if p not in hero and p["verdict"] in ("ok", "risk", "nofor")]
    rest.sort(key=lambda p: min(dist(p, h) for h in hero) if hero else 0)
    extra = []
    for k in ("risk", "ok"):
        for p in rest:
            if p["verdict"] == k and p not in extra:
                extra.append(p)
                break
    return hero, (hero + extra)[:5]


def finish(name, country, prefix, plots, source, license_, url):
    for i, p in enumerate(plots):
        p["id"] = "%s-%03d" % (prefix, i + 1)
    plots = check(plots, country)
    hero, example = choose(plots)
    # numerazione finale semplice: prima i 5 dell'esempio
    keep = example + [h for h in hero if h not in example]
    for i, p in enumerate(keep):
        p["id"] = "%s-%03d" % (prefix, i + 1)
    data = {"source": source, "license": license_, "url": url, "country": country, "computed": date.today().isoformat(),
            "hero": [p["id"] for p in hero], "example": [p["id"] for p in example], "plots": keep,
            "stats": {k: sum(1 for p in plots if p["verdict"] == k) for k in ("ok", "risk", "nofor", "other")}}
    json.dump(data, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    log(name, "→ hero", [(p["id"], p["verdict"]) for p in hero], "esempio", [(p["id"], p["verdict"]) for p in example])


def cocoa():
    path = download("https://data.source.coop/alliance-bioversity-international-ciat/sample-earth-2026-co-gh/ghana.gpkg", "/tmp/ghana.gpkg")
    g = gpd.read_file(path, layer="polygon-collection")
    log("cacao: poligoni", len(g), "colonne", list(g.columns))
    g = g[g["land_cover_id"] == 1]
    log("  cacao (land_cover_id=1):", len(g))
    plots = candidates(g, 90, 0.4, 8)
    finish("cocoa", "Ghana", "GHA-C", plots, "Sample Earth — Tree Crop Reference Dataset (Colombia, Ghana), Alliance Bioversity International–CIAT",
           "CC BY 4.0", "https://source.coop/alliance-bioversity-international-ciat/sample-earth-2026-co-gh")


def wood():
    z = download("https://zenodo.org/records/16949245/files/PFTD_Pol1.zip?download=1", "/tmp/pftd.zip")
    zf = zipfile.ZipFile(z)
    names = [n for n in zf.namelist() if n.lower().endswith(".gpkg")]
    log("legno: file nello zip", len(names), names[:40])
    pick = None
    for want in ("ghana", "cote", "ivoire", "brazil", "bra"):
        for n in names:
            if want in n.lower():
                pick = n
                break
        if pick:
            break
    pick = pick or names[0]
    log("  uso", pick)
    zf.extract(pick, "/tmp/pftd")
    path = os.path.join("/tmp/pftd", pick)
    import pyogrio
    layers = pyogrio.list_layers(path)
    log("  layer", layers.tolist() if hasattr(layers, "tolist") else layers)
    g = gpd.read_file(path, layer=layers[0][0])
    log("  poligoni", len(g), "colonne", list(g.columns))
    spcol = None
    for c in g.columns:
        if c == "geometry":
            continue
        try:
            if g[c].astype(str).str.contains("Tectona", case=False, na=False).any():
                spcol = c
                break
        except Exception:
            pass
    if spcol:
        g = g[g[spcol].astype(str).str.contains("Tectona", case=False, na=False)]
        log("  teak (colonna %s):" % spcol, len(g))
    country = "Ghana" if "ghana" in pick.lower() else ("Côte d'Ivoire" if ("cote" in pick.lower() or "ivoire" in pick.lower()) else "Brazil")
    plots = candidates(g, 90, 2, 40)
    finish("wood", country, "GHA-T" if country == "Ghana" else "WOOD", plots,
           "Planted Forest Timber Data (polygons from WRI Spatial Database of Planted Trees v2), USDA Forest Service et al.",
           "CC BY 4.0", "https://zenodo.org/records/16949245")


if __name__ == "__main__":
    which = sys.argv[1:] or ["cocoa", "wood"]
    for w in which:
        try:
            {"cocoa": cocoa, "wood": wood}[w]()
        except Exception as e:
            log("ERRORE", w, repr(e))
    open(os.path.join(OUT, "log.txt"), "w").write("\n".join(LOG))
