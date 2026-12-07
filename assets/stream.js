/* EUDRzy — verifica satellitare con avanzamento vero.
   Chiede al motore la risposta in streaming (una riga JSON per appezzamento appena verificato) e chiama
   onItem(fatti, totale) a ogni esito. Se il motore dorme (Render free) riprova fino a 4 volte e chiama onWaking.
   Risultato: {status, data}. Con successo data = {results:[…nell'ordine inviato…], quota, version, disclaimer};
   per 413/429 data è il corpo d'errore del motore ({detail:…}). Funziona anche con un motore senza streaming. */
(function () {
  window.GPStream = {
    check: async function (url, body, headers, cb) {
      cb = cb || {};
      var h = Object.assign({ "Content-Type": "application/json" }, headers || {});
      var payload = JSON.stringify(Object.assign({}, body, { stream: true })), r = null, last = null;
      for (var attempt = 0; attempt < 4; attempt++) {
        if (attempt > 0) { if (cb.onWaking) cb.onWaking(attempt); await new Promise(function (ok) { setTimeout(ok, 12000); }); }
        try { r = await fetch(url, { method: "POST", headers: h, body: payload }); if (r.status !== 502 && r.status !== 503) break; }
        catch (e) { last = e; r = null; }
      }
      if (!r) throw last || new Error("network");
      var ct = r.headers.get("content-type") || "";
      if (!r.ok || ct.indexOf("ndjson") < 0) { var d = null; try { d = await r.json(); } catch (e) { } return { status: r.status, ok: r.ok, data: d }; }
      var total = (body.plots || []).length, results = new Array(total), done = 0, tail = null;
      if (cb.onItem) cb.onItem(0, total);
      var reader = r.body.getReader(), dec = new TextDecoder(), buf = "";
      function line(l) {
        if (!l.trim()) return;
        var j = JSON.parse(l);
        if (j.start) { total = j.total || total; if (cb.onItem) cb.onItem(done, total); }
        else if (j.i != null) { results[j.i] = j.result; done++; if (cb.onItem) cb.onItem(done, total, j.result); }
        else if (j.done) tail = j;
      }
      for (;;) {
        var x = await reader.read();
        if (x.done) break;
        buf += dec.decode(x.value, { stream: true });
        var parts = buf.split("\n"); buf = parts.pop();
        parts.forEach(line);
      }
      if (buf) line(buf);
      if (!tail) throw new Error("incomplete");
      return { status: 200, ok: true, data: { results: results, quota: tail.quota, version: tail.version, disclaimer: tail.disclaimer } };
    }
  };
})();
