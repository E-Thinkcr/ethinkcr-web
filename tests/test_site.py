"""Reglas de seguridad, calidad y honestidad del sitio E-THINKCR."""
import re
from datetime import datetime, timedelta, timezone

from pathlib import Path

from conftest import SITE

CSP = ("default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests")


def _header_rules():
    text = (SITE / "_headers").read_text(encoding="utf-8")
    rules, current = {}, None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")):
            current = line.strip()
            rules[current] = {}
        else:
            k, v = line.strip().split(":", 1)
            rules[current][k.strip()] = v.strip()
    return rules


# ---------- Task 1: seguridad del servidor ----------

def test_headers_file_exact():
    h = _header_rules()["/*"]
    assert h["Content-Security-Policy"] == CSP
    assert h["Strict-Transport-Security"] == "max-age=63072000; includeSubDomains"
    assert h["X-Content-Type-Options"] == "nosniff"
    assert h["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert h["X-Frame-Options"] == "DENY"
    assert h["Cross-Origin-Opener-Policy"] == "same-origin"
    assert h["Cross-Origin-Resource-Policy"] == "same-origin"
    for feature in ("camera=()", "microphone=()", "geolocation=()", "payment=()"):
        assert feature in h["Permissions-Policy"]


def test_security_txt():
    text = (SITE / ".well-known" / "security.txt").read_text(encoding="utf-8")
    assert "Contact: mailto:esmr.20@outlook.com" in text
    assert "Preferred-Languages: es, en" in text
    m = re.search(r"^Expires: (\S+)$", text, re.M)
    assert m, "falta Expires"
    expires = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    assert now < expires < now + timedelta(days=366)


def test_no_scripts_anywhere(pages, parsed):
    for p in pages:
        page = parsed(p)
        assert page.scripts == [], f"{p} tiene <script>"
        assert page.event_handlers == [], f"{p} tiene atributos on*"


def test_no_third_party_resources(pages, parsed):
    for p in pages:
        page = parsed(p)
        for src in page.srcs:
            assert not src.startswith(("http:", "https:", "//")), f"{p}: {src}"
        for link in page.head_links:
            if link.get("rel") in ("alternate", "canonical"):
                continue
            assert not link.get("href", "").startswith(("http:", "https:", "//")), f"{p}: {link}"
    for css in SITE.rglob("*.css"):
        assert not re.search(r"url\(\s*['\"]?(https?:)?//", css.read_text(encoding="utf-8")), css


# ---------- Task 2: sistema visual ----------

FONTS = [f"fredoka-latin-{w}-normal.woff2" for w in (400, 600, 700)]
IMG_DIR = SITE / "assets" / "img"
EXPECTED_IMGS = ["logo-kids", "logo-ethinkcr", "tio-conejo", "pack-aventuras", "pack-animales",
                 "pack-tradiciones", "pack-leyendas", "biblioteca", "fortuna"]


def _css():
    return (SITE / "assets" / "css" / "styles.css").read_text(encoding="utf-8")


def test_fonts_self_hosted():
    css = _css()
    for f in FONTS:
        assert (SITE / "assets" / "fonts" / f).is_file(), f
        assert f"/assets/fonts/{f}" in css, f
    assert css.count("@font-face") >= 3
    assert "font-display: swap" in css


def test_css_has_mobile_rules():
    css = _css()
    assert "@media (max-width:" in css or "@media (min-width:" in css
    for m in re.finditer(r"(?<![-\w])width:\s*(\d+)(px|vw)", css):
        val, unit = int(m.group(1)), m.group(2)
        assert not (unit == "vw" and val > 100), m.group(0)
        assert not (unit == "px" and val > 1280), m.group(0)


def test_images_webp_and_small():
    for name in EXPECTED_IMGS:
        f = IMG_DIR / f"{name}.webp"
        assert f.is_file(), f
        assert f.stat().st_size < 120_000, (f, f.stat().st_size)
    leftovers = [p.name for p in IMG_DIR.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg")]
    assert leftovers == []
    assert (SITE / "favicon.ico").is_file()


def test_creditos_lists_font():
    text = (SITE.parent / "CREDITOS.md").read_text(encoding="utf-8")
    assert "Fredoka" in text and "SIL Open Font License" in text


# ---------- Task 3: páginas en español ----------

import json  # noqa: E402

from conftest import DATA, ParsedPage  # noqa: E402

ES_ROUTES = ["index.html", "kids/index.html", "viajes/index.html", "nosotros/index.html",
             "contacto/index.html", "legal/privacidad/index.html", "legal/terminos/index.html"]
PRODUCTS = json.loads((DATA / "products.json").read_text(encoding="utf-8"))
SITE_CFG = json.loads((DATA / "site.json").read_text(encoding="utf-8"))
STORE_PREFIX = "https://esmr.gumroad.com/l/"
# "26 cuentos" estaba prohibido mientras Gumroad tenía 21; desde el 2026-12-11 la Biblioteca tiene 26.
FORBIDDEN = [r"\bMEP\b", r"\bComit[ée]\b",
             r"\bAirbnb\b", r"\btours?\b", r"\d+\s?%"]


def es_pages():
    return [p for p in SITE.rglob("*.html") if "en" not in p.relative_to(SITE).parts[:1]]


def test_es_pages_exist():
    for r in ES_ROUTES:
        assert (SITE / r).is_file(), r


def test_lang_attribute(pages, parsed):
    for p in pages:
        expected = "en" if p.relative_to(SITE).parts[0] == "en" else "es"
        assert parsed(p).lang == expected, p


def test_single_h1(pages, parsed):
    for p in pages:
        assert parsed(p).h1_count == 1, p


def test_images_have_alt(pages, parsed):
    for p in pages:
        for img in parsed(p).imgs:
            assert img.get("alt", "").strip(), (p, img)
            assert img.get("width") and img.get("height"), (p, img)


def test_external_links_safe(pages, parsed):
    for p in pages:
        for href, rel in parsed(p).links:
            if href.startswith("http"):
                assert "noopener" in rel and "noreferrer" in rel, (p, href)


def test_buy_links_only_gumroad(pages, parsed):
    for p in pages:
        page = parsed(p)
        assert "amazon." not in p.read_text(encoding="utf-8").lower(), p
        for tag, a in page.elements:
            if tag == "a" and "btn--buy" in a.get("class", ""):
                assert a["href"].startswith(STORE_PREFIX), (p, a["href"])


def test_product_cards_match_json(pages):
    by_id = {x["id"]: x for x in PRODUCTS}
    seen = set()
    for p in pages:
        html = p.read_text(encoding="utf-8")
        for m in re.finditer(r'data-product="([^"]+)"(.*?)</article>', html, re.S):
            pid, body = m.group(1), m.group(2)
            assert pid in by_id, (p, pid)
            seen.add(pid)
            assert by_id[pid]["url"] in body, (p, pid)
            st = re.search(r'<span class="stories">(\d+)</span>', body)
            if by_id[pid]["stories"] is None:
                assert st is None, (p, pid)
            else:
                assert st and int(st.group(1)) == by_id[pid]["stories"], (p, pid)
    assert seen == set(by_id), set(by_id) - seen


def test_forbidden_phrases(pages, parsed):
    for p in pages:
        text = parsed(p).text
        for pat in FORBIDDEN:
            assert not re.search(pat, text, re.I), (p, pat)


def test_sections_declare_audience(parsed):
    kids = parsed(SITE / "kids/index.html")
    assert "section--kids" in kids.classes and "familias" in kids.text.lower()
    trav = parsed(SITE / "viajes/index.html")
    assert "section--travels" in trav.classes and "Sección Adultos" in trav.text


def test_home_offers_both_paths(parsed):
    home = parsed(SITE / "index.html")
    hrefs = [h for h, _ in home.links]
    assert "/kids/" in hrefs and "/viajes/" in hrefs
    assert "Para niños" in home.text and "Para adultos" in home.text


def test_footer_copyright(pages, parsed):
    for p in pages:
        t = parsed(p).text
        assert ("© 2026 E-THINKCR. Todos los derechos reservados." in t
                or "© 2026 E-THINKCR. All rights reserved." in t), p


def test_contact_mailto_only(pages, parsed):
    assert f"mailto:{SITE_CFG['contact_email']}" in [h for h, _ in parsed(SITE / "contacto/index.html").links]
    for p in pages:
        assert parsed(p).forms == 0, p


# ---------- Task 4: inglés y hreflang ----------

from conftest import BASE_URL  # noqa: E402


def _route_url(rel: Path) -> str:
    s = "/" + rel.as_posix()
    return s[: -len("index.html")] if s.endswith("index.html") else s


def test_en_mirrors_es():
    es = {p.relative_to(SITE) for p in es_pages()}
    en = {p.relative_to(SITE / "en") for p in (SITE / "en").rglob("*.html")}
    assert es == en, (es ^ en)


def test_hreflang_pairs(pages, parsed):
    for p in pages:
        if p.name == "404.html":
            continue
        rel = p.relative_to(SITE)
        is_en = rel.parts[0] == "en"
        es_rel = rel.relative_to("en") if is_en else rel
        es_url = BASE_URL + _route_url(es_rel)
        en_url = BASE_URL + "/en" + _route_url(es_rel)
        h = parsed(p).hreflangs
        assert h.get("es") == es_url, (p, h)
        assert h.get("en") == en_url, (p, h)
        assert h.get("x-default") == es_url, (p, h)


def test_en_pages_link_within_en(parsed):
    for p in (SITE / "en").rglob("*.html"):
        page = parsed(p)
        for tag, a in page.elements:
            href = a.get("href", "")
            if tag != "a" or not href.startswith("/") or "lang-switch" in a.get("class", ""):
                continue
            assert href.startswith("/en/"), (p, href)


def test_internal_links_resolve(pages, parsed):
    for p in pages:
        for href, _ in parsed(p).links:
            if not href.startswith("/") or href.startswith("//"):
                continue
            path = href.split("#")[0]
            target = SITE / path.lstrip("/")
            if path.endswith("/"):
                target = target / "index.html"
            assert target.is_file(), (p, href)


# ---------- Task 5: páginas legales ----------

PRIVACY_REQ = {
    "es": ["E-THINKCR", "8968", "COPPA", "no usa cookies", "no recopilamos datos de niños",
           "Gumroad", "acceso", "rectificación", "supresión"],
    "en": ["E-THINKCR", "8968", "COPPA", "uses no cookies", "do not collect data from children",
           "Gumroad", "access", "rectification", "deletion"],
}
TERMS_REQ = {
    "es": ["uso personal y familiar", "© E-THINKCR", "dominio público", "padres", "Última actualización", "Costa Rica"],
    "en": ["personal and family use", "© E-THINKCR", "public domain", "parents", "Last updated", "Costa Rica"],
}


def _legal(lang, name):
    return SITE / ("en/" if lang == "en" else "") / "legal" / name.replace(".html", "") / "index.html"


def test_privacy_required_content(parsed):
    for lang, needles in PRIVACY_REQ.items():
        page = parsed(_legal(lang, "privacidad.html"))
        for n in needles:
            assert n.lower() in page.text.lower(), (lang, n)
        assert SITE_CFG["contact_email"] in page.text, lang
        assert "https://gumroad.com/privacy" in [h for h, _ in page.links], lang


def test_terms_required_content(parsed):
    for lang, needles in TERMS_REQ.items():
        page = parsed(_legal(lang, "terminos.html"))
        for n in needles:
            assert n.lower() in page.text.lower(), (lang, n)


def test_footer_links_legal(pages, parsed):
    for p in pages:
        hrefs = [h for h, _ in parsed(p).links]
        prefix = "/en" if p.relative_to(SITE).parts[0] == "en" else ""
        assert f"{prefix}/legal/privacidad/" in hrefs and f"{prefix}/legal/terminos/" in hrefs, p


# ---------- Task 6: SEO y Open Graph ----------

def _indexable(pages):
    return [p for p in pages if p.name != "404.html"]


def test_meta_per_page(pages, parsed):
    titles = set()
    for p in _indexable(pages):
        page = parsed(p)
        t = page.title.strip()
        assert t and len(t) <= 60 and t not in titles, (p, t)
        titles.add(t)
        d = page.meta("description")
        assert d and len(d) <= 160, (p, d)
        for k in ("og:title", "og:description", "og:image", "og:locale", "og:url", "og:type"):
            assert page.meta(k), (p, k)
        assert page.meta("og:image") == BASE_URL + "/og.png"
        canon = [l["href"] for l in page.head_links if l.get("rel") == "canonical"]
        assert canon == [page.hreflangs["en" if p.relative_to(SITE).parts[0] == "en" else "es"]], p


def test_og_image_size():
    from PIL import Image
    with Image.open(SITE / "og.png") as im:
        assert im.size == (1200, 630)
    assert (SITE / "og.png").stat().st_size < 300_000


def test_sitemap_complete(pages, parsed):
    xml = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    locs = set(re.findall(r"<loc>([^<]+)</loc>", xml))
    expected = set()
    for p in _indexable(pages):
        expected.update(parsed(p).hreflangs[k] for k in ("es", "en"))
    assert locs == expected
    assert xml.count('xhtml:link rel="alternate"') == 3 * len(locs)


def test_404_noindex(parsed):
    for p in (SITE / "404.html", SITE / "en" / "404.html"):
        assert parsed(p).meta("robots") == "noindex", p


# ---------- Task 7: peso por página ----------

def test_page_weight(pages, parsed):
    css = SITE / "assets/css/styles.css"
    font = SITE / "assets/fonts/fredoka-latin-600-normal.woff2"
    fonts_total = sum(f.stat().st_size for f in (SITE / "assets/fonts").glob("*.woff2"))
    for p in pages:
        page = parsed(p)
        imgs = {img["src"] for img in page.imgs}
        total = p.stat().st_size + css.stat().st_size + fonts_total
        total += sum((SITE / s.lstrip("/")).stat().st_size for s in imgs)
        assert font.is_file()
        assert total < 500_000, (p, total)


# ---------- Revisión final ----------

def test_urls_have_no_html_extension(pages, parsed):
    """Cloudflare Pages redirige /x.html a /x: los enlaces, canonical y sitemap deben usar la URL final."""
    for p in pages:
        page = parsed(p)
        for href, _ in page.links:
            assert not (href.startswith("/") and href.endswith(".html")), (p, href)
        for l in page.head_links:
            if l.get("rel") in ("canonical", "alternate"):
                assert not l["href"].endswith(".html"), (p, l["href"])
    assert ".html<" not in (SITE / "sitemap.xml").read_text(encoding="utf-8")


def test_social_links_on_every_page(pages, parsed):
    """Las redes de E-THINKCR aparecen en el pie de todas las páginas."""
    for p in pages:
        hrefs = [h for h, _ in parsed(p).links]
        for s in SITE_CFG["social"]:
            assert s["url"] in hrefs, (p, s["name"])


# ---------- Secciones por país ----------

COUNTRY_CODES = {"cr", "mx", "us"}


def test_products_have_country():
    for p in PRODUCTS:
        assert p.get("country") in COUNTRY_CODES, p["id"]


def test_kids_has_country_sections():
    for rel in ("kids/index.html", "en/kids/index.html"):
        html = (SITE / rel).read_text(encoding="utf-8")
        for cid in ("costa-rica", "mexico", "usa"):
            assert f'id="{cid}"' in html, (rel, cid)
            assert f'href="#{cid}"' in html, (rel, cid)


def test_cards_sit_in_their_country(pages):
    by_id = {x["id"]: x for x in PRODUCTS}
    ids = {"cr": "costa-rica", "mx": "mexico", "us": "usa"}
    for p in pages:
        html = p.read_text(encoding="utf-8")
        for sec in re.finditer(r'<section class="country" id="([^"]+)"(.*?)</section>', html, re.S):
            for pid in re.findall(r'data-product="([^"]+)"', sec.group(2)):
                assert ids[by_id[pid]["country"]] == sec.group(1), (p, pid)
