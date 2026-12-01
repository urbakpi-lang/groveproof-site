// Controllo statico: ogni file JS e ogni script inline di ogni pagina deve essere sintatticamente valido.
// Uso: node tests/static_check.mjs   (esce con codice 1 al primo errore)
import fs from "fs"; import path from "path"; import { execFileSync } from "child_process";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
let bad = 0;
for (const f of fs.readdirSync(path.join(root, "assets")).filter(f => f.endsWith(".js"))) {
  try { execFileSync(process.execPath, ["--check", path.join(root, "assets", f)], { stdio: "pipe" }); }
  catch (e) { bad++; console.error("JS ERROR assets/" + f + "\n" + String(e.stderr).slice(0, 400)); }
}
const dirs = ["", "de", "it", "fr", "es", "pl"];
let pages = 0;
for (const d of dirs) {
  const dir = path.join(root, d);
  if (!fs.existsSync(dir)) continue;
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".html"))) {
    pages++;
    const t = fs.readFileSync(path.join(dir, f), "utf8");
    for (const m of t.matchAll(/<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g)) {
      if (/ld\+json/.test(m[1])) { try { JSON.parse(m[2]); } catch (e) { bad++; console.error("JSON-LD ERROR " + path.join(d, f) + ": " + e.message); } continue; }
      try { new Function(m[2]); } catch (e) { bad++; console.error("INLINE SCRIPT ERROR " + path.join(d, f) + ": " + e.message); }
    }
  }
}
console.log(`static check: ${pages} pages, ${bad} error(s)`);
process.exit(bad ? 1 : 0);
