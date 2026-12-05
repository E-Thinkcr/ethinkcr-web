"""Convierte el material original de E-THINKCR a imágenes WebP livianas para el sitio.

Uso: python3 -I scripts/build_images.py [carpeta_origen]
carpeta_origen: copia de Documentos\E-THINKCR (por defecto, ./material).
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "assets" / "img"
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "material"

# nombre de salida -> (archivo de origen, ancho máximo)
JOBS = {
    "logo-kids": ("Kids/perfil_kids.png", 320),
    "logo-ethinkcr": ("logo_completo.png", 320),
    "tio-conejo": ("Kids/Gumroad/Imagenes/Gratis_Tio_Conejo_cover.png", 800),
    "pack-aventuras": ("Kids/Gumroad/Imagenes/Pack_Aventuras_cover.png", 800),
    "pack-animales": ("Kids/Gumroad/Imagenes/Pack_Animales_cover.png", 800),
    "pack-tradiciones": ("Kids/Gumroad/Imagenes/Pack_Tradiciones_cover.png", 800),
    "pack-leyendas": ("Kids/Gumroad/Imagenes/Pack_Leyendas_cover.png", 800),
    "biblioteca": ("Kids/Gumroad/Imagenes/Biblioteca_Completa_cover.png", 800),
    "fortuna": ("Viajes/La Fortuna/portada_gumroad.png", 800),
}


def resize(img: Image.Image, max_w: int) -> Image.Image:
    if img.width <= max_w:
        return img
    h = round(img.height * max_w / img.width)
    return img.resize((max_w, h), Image.LANCZOS)


def build_og() -> None:
    """Imagen de 1200x630 que se muestra al compartir el sitio en redes."""
    canvas = Image.new("RGB", (1200, 630), (255, 248, 236))
    logo = Image.open(SRC / "Kids/perfil_kids.png").convert("RGBA").resize((470, 470), Image.LANCZOS)
    canvas.paste(logo, (45, 80), logo)
    for i, rel in enumerate(["Kids/Gumroad/Imagenes/Pack_Tradiciones_cover.png",
                             "Viajes/La Fortuna/portada_gumroad.png"]):
        cover = Image.open(SRC / rel).convert("RGB").resize((560, 315), Image.LANCZOS)
        framed = Image.new("RGB", (572, 327), (45, 48, 71))
        framed.paste(cover, (6, 6))
        canvas.paste(framed, (590, i * 303))
    canvas.save(ROOT / "site" / "og.png", optimize=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (rel, max_w) in JOBS.items():
        img = resize(Image.open(SRC / rel).convert("RGB"), max_w)
        img.save(OUT / f"{name}.webp", "WEBP", quality=80, method=6)
        print(f"{name}.webp {img.width}x{img.height}")
    build_og()
    Image.open(SRC / "Kids/perfil_kids.png").convert("RGBA").save(
        ROOT / "site" / "favicon.ico", sizes=[(32, 32), (48, 48)])


if __name__ == "__main__":
    main()
