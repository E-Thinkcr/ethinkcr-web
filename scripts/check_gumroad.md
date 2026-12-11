# Revisión contra la tienda en vivo (esmr.gumroad.com)

Hacer esta revisión antes de cada publicación y cada vez que cambie un producto en Gumroad.
Si algo no coincide, se corrige en `data/products.json`, se corre `python3 -I scripts/build_pages.py`
y después `python3 -m pytest -q`.

| Fecha | Producto | URL responde | Cuentos en Gumroad | Cuentos en el sitio | Precio | Resultado |
|---|---|---|---|---|---|---|
| 2026-12-05 | Tío Conejo (gratis) | sí | 1 | 1 | gratis | OK |
| 2026-12-05 | Pack Aventuras Ticas | sí | 5 | 5 | $5 | OK |
| 2026-12-05 | Pack Animales de Costa Rica | sí | 5 | 5 | $5 | OK |
| 2026-12-05 | Pack Tradiciones Ticas | sí (`kids-tradiciones`) | 5 | 5 | $5 | OK |
| 2026-12-05 | Pack Cuentos y Leyendas | sí | 6 | 6 | $5 | OK |
| 2026-12-05 | Biblioteca Completa | sí | 21 | 21 | $10 | OK |
| 2026-12-05 | La Fortuna · demo | sí | — | — | gratis | OK |
| 2026-12-05 | La Fortuna · guía | sí | — | — | $9 | OK |

**Importante:** cuando se suban a Gumroad los paquetes nuevos (26 cuentos), hay que actualizar los números aquí y en `data/products.json` **el mismo día**.

| Fecha | Producto | URL responde | Cuentos en Gumroad | Cuentos en el sitio | Precio | Resultado |
|---|---|---|---|---|---|---|
| 2026-12-11 | Pack Aventuras Ticas | sí | 6 | 6 | $5 | Corregido (antes 5) |
| 2026-12-11 | Pack Animales de Costa Rica | sí | 7 | 7 | $5 | Corregido (antes 5) |
| 2026-12-11 | Pack Tradiciones Ticas | sí | 6 | 6 | $5 | Corregido (antes 5) |
| 2026-12-11 | Pack Cuentos y Leyendas | sí | 7 | 7 | $5 | Corregido (antes 6) |
| 2026-12-11 | Biblioteca Completa | sí | 26 | 26 | $10 | Corregido (antes 21) |
