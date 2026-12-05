# Sitio web oficial de E-THINKCR

Sitio estático bilingüe (español / inglés) de **E-Thinkcr for Kids** y **E-Think Travels**.
Las compras se hacen en Gumroad (esmr.gumroad.com).

- `site/`: lo que se publica (Cloudflare Pages, sin paso de build).
- `site/_headers`: cabeceras de seguridad (CSP, HSTS, etc.).
- `data/products.json`: lista única de productos; los tests la comparan con las páginas.
- `tests/`: revisiones automáticas con `python3 -m pytest -q`.
- `scripts/build_images.py`: convierte las portadas a WebP.

Sin JavaScript, sin cookies, sin formularios y sin recursos de terceros.
