/* EUDRzy — lettura minima di file Excel (.xlsx) nel browser, senza librerie esterne.
   Legge il primo foglio e lo restituisce come testo separato da tabulazioni (per il validatore GeoJSON).
   Un .xlsx è un archivio ZIP di file XML: qui si legge l'indice dello ZIP e si decomprimono
   solo i 4 file che servono con DecompressionStream (presente in tutti i browser moderni). */
(function () {
  var X = window.GPXLSX = {};

  function u16(d, o) { return d.getUint16(o, true); }
  function u32(d, o) { return d.getUint32(o, true); }

  function entries(buf) {
    var d = new DataView(buf), n = buf.byteLength, eocd = -1;
    for (var i = n - 22; i >= Math.max(0, n - 65558); i--) { if (u32(d, i) === 0x06054b50) { eocd = i; break; } }
    if (eocd < 0) throw new Error("not_zip");
    var count = u16(d, eocd + 10), p = u32(d, eocd + 16), out = {}, dec = new TextDecoder();
    for (var k = 0; k < count; k++) {
      if (u32(d, p) !== 0x02014b50) throw new Error("bad_zip");
      var method = u16(d, p + 10), csize = u32(d, p + 20), nlen = u16(d, p + 28), elen = u16(d, p + 30), clen = u16(d, p + 32), off = u32(d, p + 42);
      var name = dec.decode(new Uint8Array(buf, p + 46, nlen));
      out[name] = { method: method, csize: csize, off: off };
      p += 46 + nlen + elen + clen;
    }
    return out;
  }

  async function read(buf, e) {
    var d = new DataView(buf);
    if (u32(d, e.off) !== 0x04034b50) throw new Error("bad_zip");
    var start = e.off + 30 + u16(d, e.off + 26) + u16(d, e.off + 28);
    var raw = new Uint8Array(buf, start, e.csize);
    if (e.method === 0) return new TextDecoder().decode(raw);
    if (e.method !== 8) throw new Error("zip_method");
    var ds = new Blob([raw]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
    return await new Response(ds).text();
  }

  function xml(t) { return new DOMParser().parseFromString(t, "application/xml"); }
  function all(doc, tag) { return Array.prototype.slice.call(doc.getElementsByTagNameNS("*", tag)); }
  function colIndex(ref) { var m = /^([A-Z]+)/.exec(ref || ""), n = 0; if (!m) return -1; for (var i = 0; i < m[1].length; i++) n = n * 26 + (m[1].charCodeAt(i) - 64); return n - 1; }
  function text(el) { return all(el, "t").map(function (t) { return t.textContent; }).join(""); }

  // -> Promise<string> (TSV del primo foglio)
  X.toTsv = async function (buf) {
    var z = entries(buf);
    if (!z["xl/workbook.xml"]) throw new Error("not_xlsx");
    var wb = xml(await read(buf, z["xl/workbook.xml"])), sheets = all(wb, "sheet");
    var target = "xl/worksheets/sheet1.xml";
    if (sheets.length && z["xl/_rels/workbook.xml.rels"]) {
      var rid = sheets[0].getAttribute("r:id") || sheets[0].getAttributeNS("http://schemas.openxmlformats.org/officeDocument/2006/relationships", "id");
      var rels = xml(await read(buf, z["xl/_rels/workbook.xml.rels"]));
      all(rels, "Relationship").forEach(function (r) {
        if (r.getAttribute("Id") === rid) { var t = r.getAttribute("Target") || ""; target = t.charAt(0) === "/" ? t.slice(1) : "xl/" + t.replace(/^\.\//, ""); }
      });
    }
    if (!z[target]) throw new Error("no_sheet");
    var shared = [];
    if (z["xl/sharedStrings.xml"]) shared = all(xml(await read(buf, z["xl/sharedStrings.xml"])), "si").map(text);
    var sh = xml(await read(buf, z[target])), rows = [];
    all(sh, "row").forEach(function (row) {
      var cells = [];
      all(row, "c").forEach(function (c, i) {
        var idx = colIndex(c.getAttribute("r")); if (idx < 0) idx = i;
        var t = c.getAttribute("t"), v = c.getElementsByTagNameNS("*", "v")[0], val = "";
        if (t === "s") val = shared[+((v && v.textContent) || 0)] || "";
        else if (t === "inlineStr") val = text(c);
        else if (t === "b") val = v && v.textContent === "1" ? "TRUE" : "FALSE";
        else val = v ? v.textContent : "";
        cells[idx] = String(val).replace(/[\t\r\n]+/g, " ").trim();
      });
      for (var k = 0; k < cells.length; k++) if (cells[k] == null) cells[k] = "";
      if (cells.some(function (x) { return x !== ""; })) rows.push(cells.join("\t"));
    });
    return rows.join("\n");
  };
})();
