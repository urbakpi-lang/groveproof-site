// Stampa in JSON {start, end, value} del letterale oggetto JS che segue il marcatore dato.
// Uso: node tools/js_literal.mjs <file> "<marcatore>"   (usato da tools/build_commodity.py)
import fs from "fs"; import vm from "vm";
const [file, marker] = process.argv.slice(2);
const src = fs.readFileSync(file, "utf8");
const i = src.indexOf(marker); if (i < 0) { console.error("marcatore non trovato: " + marker); process.exit(1); }
let j = src.indexOf("{", i), d = 0, k = j, q = null;
for (; k < src.length; k++) {
  const c = src[k];
  if (q) { if (c === "\\") { k++; continue; } if (c === q) q = null; continue; }
  if (c === "/" && src[k + 1] === "/") { k = src.indexOf("\n", k); continue; }
  if (c === '"' || c === "'" || c === "`") { q = c; continue; }
  if (c === "{") d++; else if (c === "}") { d--; if (d === 0) break; }
}
// posizioni in caratteri JS (UTF-16): le convertiamo in code point per Python
const cp = (n) => [...src.slice(0, n)].length;
process.stdout.write(JSON.stringify({ start: cp(j), end: cp(k + 1), value: vm.runInNewContext("(" + src.slice(j, k + 1) + ")") }));
