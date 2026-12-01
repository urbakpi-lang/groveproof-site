/* GroveProof · lettura di foto e PDF scansionati direttamente nel browser.
   Tesseract.js (Apache 2.0) e pdf.js (Apache 2.0), ospitati su groveproof.com: l'immagine non lascia il dispositivo.
   Si carica solo quando serve (circa 6–8 MB la prima volta, poi dalla cache del browser). */
(function () {
  var BASE = (document.currentScript && document.currentScript.src || location.href).replace(/[^\/]*$/, "");
  var LANGS = { en: "eng", de: "deu", it: "ita", fr: "fra", es: "spa", pl: "pol" };
  var workers = {};

  function loadScript(src) {
    return new Promise(function (res, rej) {
      if (window.Tesseract) return res();
      var s = document.createElement("script"); s.src = src; s.onload = res; s.onerror = function () { rej(new Error("ocr_load")); };
      document.head.appendChild(s);
    });
  }

  async function worker(uiLang, onProgress) {
    var langs = "eng" + (LANGS[uiLang] && LANGS[uiLang] !== "eng" ? "+" + LANGS[uiLang] : "");
    if (workers[langs]) return workers[langs];
    await loadScript(BASE + "tesseract.min.js");
    workers[langs] = window.Tesseract.createWorker(langs, 1, {
      workerPath: BASE + "worker.min.js", corePath: BASE, langPath: BASE + "lang", gzip: true,
      workerBlobURL: false,
      logger: function (m) { if (onProgress && m && typeof m.progress === "number") onProgress(m.status, m.progress); }
    });
    return workers[langs];
  }

  // foto del telefono: ridimensiona (max 2400 px sul lato lungo) e porta in scala di grigi
  function prepImage(src) {
    return new Promise(function (res, rej) {
      var img = new Image();
      img.onload = function () {
        var k = Math.min(1, 2400 / Math.max(img.width, img.height)), c = document.createElement("canvas");
        c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
        var g = c.getContext("2d"); g.drawImage(img, 0, 0, c.width, c.height);
        try {
          var d = g.getImageData(0, 0, c.width, c.height), p = d.data;
          for (var i = 0; i < p.length; i += 4) { var y = 0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2]; p[i] = p[i + 1] = p[i + 2] = y; }
          g.putImageData(d, 0, 0);
        } catch (e) { }
        URL.revokeObjectURL(img.src); res(c);
      };
      img.onerror = function () { rej(new Error("image_unreadable")); };
      img.src = URL.createObjectURL(src);
    });
  }

  async function pdfPages(file, maxPages) {
    var pdfjs = await import(BASE + "pdf.min.mjs");
    pdfjs.GlobalWorkerOptions.workerSrc = BASE + "pdf.worker.min.mjs";
    var doc = await pdfjs.getDocument({ data: new Uint8Array(await file.arrayBuffer()) }).promise, out = [];
    for (var n = 1; n <= Math.min(doc.numPages, maxPages || 3); n++) {
      var page = await doc.getPage(n), vp = page.getViewport({ scale: 2.2 }), c = document.createElement("canvas");
      c.width = Math.round(vp.width); c.height = Math.round(vp.height);
      await page.render({ canvasContext: c.getContext("2d"), viewport: vp }).promise;
      out.push(c);
    }
    return out;
  }

  /* Restituisce il testo letto da un'immagine o da un PDF scansionato. */
  window.GP = window.GP || {};
  GP.ocr = async function (file, uiLang, onProgress) {
    var isPdf = /pdf/i.test(file.type) || /\.pdf$/i.test(file.name || "");
    var canvases = isPdf ? await pdfPages(file, 3) : [await prepImage(file)];
    try { GP.ocrPreview = canvases[0].toDataURL("image/jpeg", 0.75); } catch (e) { GP.ocrPreview = null; }
    var w = await worker(uiLang, onProgress), text = [];
    for (var i = 0; i < canvases.length; i++) {
      var r = await w.recognize(canvases[i]);
      text.push(r.data.text || "");
      if (onProgress) onProgress("page", (i + 1) / canvases.length);
    }
    return text.join("\n");
  };
})();
