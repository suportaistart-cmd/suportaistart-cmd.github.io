# Meșteri la Ușă

Platformă gratuită de anunțuri și meseriași: clientul postează problema, meseriașii din oraș trimit oferte sigilate, clientul alege și îl sună direct.

- Site static (HTML + JS, fără framework), funcționează pe orice hosting; aici pe GitHub Pages.
- Date comune pentru toți vizitatorii într-un document JSON (`config.js`), cu copie de siguranță în `data.json`.
- `tools/intretinere.py` rulează singur zilnic (GitHub Actions): verifică datele, le recreează dacă dispar, șterge ce e vechi, face backup.
- `tools/genereaza.py` generează paginile SEO pe meserie, serviciu și oraș, paginile legale și `sitemap.xml`.
- Aplicație instalabilă (PWA): `manifest.webmanifest`, `sw.js` (offline + număr pe iconiță).
