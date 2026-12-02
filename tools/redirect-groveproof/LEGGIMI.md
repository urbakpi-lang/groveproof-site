# Reindirizzamento groveproof.com → eudrzy.com

Va in un repository GitHub **separato** (es. `urbakpi-lang/groveproof-redirect`), pubblicato con GitHub Pages
e dominio personalizzato `groveproof.com`. Non va nel sito principale.

- `index.html` e `404.html` sono identici: qualunque indirizzo (anche `/o.html?...` dei QR e `/r.html?...`)
  viene mandato alla stessa pagina su eudrzy.com, con parametri e ancora.
- GitHub Pages non permette veri 301: il passaggio avviene via JavaScript (con meta refresh di riserva).
  Per gli utenti, i QR stampati e i link è indifferente; per Google contano soprattutto i canonical,
  che nel sito nuovo puntano già a eudrzy.com.
- DNS di groveproof.com: invariato (record A di GitHub Pages + CNAME www). Resend e ImprovMX di
  groveproof.com restano attivi finché le email non sono passate al nuovo dominio.
