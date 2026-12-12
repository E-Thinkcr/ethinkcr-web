"""Genera las páginas HTML estáticas de E-THINKCR a partir de data/*.json y de los textos de abajo.

El resultado (site/**/*.html) se guarda en el repositorio y se publica tal cual: el sitio
no ejecuta nada en el navegador. Uso: python3 -I scripts/build_pages.py
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = ROOT / "data"
CFG = json.loads((DATA / "site.json").read_text(encoding="utf-8"))
PRODUCTS = json.loads((DATA / "products.json").read_text(encoding="utf-8"))
BASE = CFG["base_url"]
EMAIL = CFG["contact_email"]
LANGS = ["es", "en"]

# Rutas de cada página (iguales en ambos idiomas; el inglés vive bajo /en/).
ROUTES = {
    "home": "index.html",
    "kids": "kids/index.html",
    "viajes": "viajes/index.html",
    "nosotros": "nosotros/index.html",
    "contacto": "contacto/index.html",
    "privacidad": "legal/privacidad/index.html",
    "terminos": "legal/terminos/index.html",
    "404": "404.html",
}

T = {
    "es": {
        "skip": "Saltar al contenido",
        "nav": [("home", "Inicio"), ("kids", "Para niños"), ("viajes", "Para adultos"),
                ("nosotros", "Nosotros"), ("contacto", "Contacto")],
        "other_lang": "English",
        "other_lang_label": "Read this page in English",
        "copyright": "© 2026 E-THINKCR. Todos los derechos reservados.",
        "privacy": "Privacidad",
        "terms": "Términos de uso",
        "secure": "Las compras se procesan de forma segura en Gumroad. Este sitio no usa cookies ni recopila datos.",
        "stories": "cuentos",
        "story": "cuento",
        "free": "Gratis",
        "buy": "Ver en la tienda",
        "get_free": "Descargar gratis",
        "bilingual": "Español + English",
        "main_nav": "Menú principal",
        "footer_nav": "Enlaces legales",
        "logo_alt": "Logo de E-Thinkcr for Kids",
        "social_label": "Redes sociales de E-THINKCR",
    },
    "en": {
        "skip": "Skip to content",
        "nav": [("home", "Home"), ("kids", "For kids"), ("viajes", "For adults"),
                ("nosotros", "About us"), ("contacto", "Contact")],
        "other_lang": "Español",
        "other_lang_label": "Leer esta página en español",
        "copyright": "© 2026 E-THINKCR. All rights reserved.",
        "privacy": "Privacy",
        "terms": "Terms of use",
        "secure": "Purchases are processed securely by Gumroad. This site uses no cookies and collects no data.",
        "stories": "stories",
        "story": "story",
        "free": "Free",
        "buy": "View in store",
        "get_free": "Free download",
        "bilingual": "English + Español",
        "main_nav": "Main menu",
        "footer_nav": "Legal links",
        "logo_alt": "E-Thinkcr for Kids logo",
        "social_label": "E-THINKCR social media",
    },
}


def url(lang: str, key: str) -> str:
    """Ruta absoluta (desde la raíz del sitio) de una página en un idioma."""
    route = ROUTES[key]
    path = "/" + route.replace("index.html", "")
    return path if lang == "es" else "/en" + path


def ext(href: str, text: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{escape(href)}" rel="noopener noreferrer">{text}</a>'


def layout(lang: str, key: str, title: str, description: str, main: str, robots: str = "") -> str:
    t = T[lang]
    nav = "".join(
        f'<a href="{url(lang, k)}"{" aria-current=\"page\"" if k == key else ""}>{label}</a>'
        for k, label in t["nav"]
    )
    other = "en" if lang == "es" else "es"
    other_href = url(other, key if key != "404" else "home")
    robots_meta = f'\n  <meta name="robots" content="{robots}">' if robots else ""
    social_meta = ""
    if key != "404":
        es_url, en_url = BASE + url("es", key), BASE + url("en", key)
        own = es_url if lang == "es" else en_url
        social_meta = (f'\n  <link rel="canonical" href="{own}">'
                       f'\n  <meta property="og:type" content="website">'
                       f'\n  <meta property="og:site_name" content="E-THINKCR">'
                       f'\n  <meta property="og:title" content="{escape(title)}">'
                       f'\n  <meta property="og:description" content="{escape(description)}">'
                       f'\n  <meta property="og:url" content="{own}">'
                       f'\n  <meta property="og:image" content="{BASE}/og.png">'
                       f'\n  <meta property="og:image:width" content="1200">'
                       f'\n  <meta property="og:image:height" content="630">'
                       f'\n  <meta property="og:locale" content="{"es_CR" if lang == "es" else "en_US"}">'
                       f'\n  <meta name="twitter:card" content="summary_large_image">')
        robots_meta += (f'\n  <link rel="alternate" hreflang="es" href="{es_url}">'
                        f'\n  <link rel="alternate" hreflang="en" href="{en_url}">'
                        f'\n  <link rel="alternate" hreflang="x-default" href="{es_url}">')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">{robots_meta}{social_meta}
  <link rel="preload" href="/assets/fonts/fredoka-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/styles.css">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <meta name="theme-color" content="#FFF8EC">
</head>
<body>
  <a class="skip-link" href="#contenido">{t["skip"]}</a>
  <header class="site-header">
    <div class="container">
      <a class="brand" href="{url(lang, "home")}">
        <img src="/assets/img/logo-kids.webp" alt="{t["logo_alt"]}" width="320" height="320">
        <span>E-THINKCR</span>
      </a>
      <nav class="nav" aria-label="{t["main_nav"]}">{nav}</nav>
      <a class="lang-switch" href="{other_href}" hreflang="{other}" lang="{other}" aria-label="{t["other_lang_label"]}">{t["other_lang"]}</a>
    </div>
  </header>
  <main id="contenido">
{main}
  </main>
  <footer class="site-footer">
    <div class="container">
      <div>
        <p>{t["copyright"]}</p>
        <p>{t["secure"]}</p>
      </div>
      <ul class="footer-links footer-social" aria-label="{t["social_label"]}">
        {"".join(f"<li>{ext(x['url'], x['name'])}</li>" for x in CFG["social"])}
      </ul>
      <nav aria-label="{t["footer_nav"]}">
        <ul class="footer-links">
          <li><a href="{url(lang, "privacidad")}">{t["privacy"]}</a></li>
          <li><a href="{url(lang, "terminos")}">{t["terms"]}</a></li>
          <li><a href="{url(lang, "contacto")}">{t["nav"][4][1]}</a></li>
        </ul>
      </nav>
    </div>
  </footer>
</body>
</html>
"""


def card(lang: str, p: dict) -> str:
    t = T[lang]
    name = escape(p[f"name_{lang}"])
    is_free = p["price"] == "free"
    price = t["free"] if is_free else p["price"]
    stories = ""
    if p["stories"] is not None:
        word = t["story"] if p["stories"] == 1 else t["stories"]
        stories = f'<span class="badge"><span class="stories">{p["stories"]}</span> {word}</span>'
    button = ext(p["url"], t["get_free"] if is_free else t["buy"], "btn btn--primary btn--buy")
    return f"""        <article class="card" data-product="{p["id"]}">
          <img class="card__img" src="/assets/img/{p["img"]}.webp" alt="{escape(p[f"name_{lang}"])}" width="800" height="450" loading="lazy">
          <div class="card__body">
            <h3>{name}</h3>
            <div class="card__meta">{stories}<span class="badge">{t["bilingual"]}</span><span class="card__price">{price}</span></div>
            <p>{escape(p[f"desc_{lang}"])}</p>
            {button}
          </div>
        </article>"""


def cards(lang: str, section: str, country: str | None = None) -> str:
    return "\n".join(card(lang, p) for p in PRODUCTS
                     if p["section"] == section and (country is None or p["country"] == country))


# Países de cada sección, en el orden en que se muestran. Para abrir un país nuevo:
# agregarlo aquí y poner "country" en sus productos de data/products.json.
COUNTRIES = {
    "cr": {"id": "costa-rica", "es": "Costa Rica", "en": "Costa Rica"},
    "mx": {"id": "mexico", "es": "México", "en": "Mexico"},
    "us": {"id": "usa", "es": "Estados Unidos (USA)", "en": "United States (USA)"},
}
SECTION_COUNTRIES = {"kids": ["cr", "mx", "us"], "travels": ["cr"]}
SOON = {
    "es": "Próximamente: estamos preparando los primeros cuentos de {name}.",
    "en": "Coming soon: we are preparing the first stories from {name}.",
}
COUNTRY_NAV = {"es": "Elegir país", "en": "Choose a country"}


def country_sections(lang: str, section: str) -> str:
    """Una sección por país (con su título y ancla) y un menú para saltar entre ellas."""
    codes = SECTION_COUNTRIES[section]
    parts = []
    if len(codes) > 1:
        links = "".join(f'<li><a class="btn btn--ghost" href="#{COUNTRIES[c]["id"]}">{COUNTRIES[c][lang]}</a></li>'
                        for c in codes)
        parts.append(f'        <nav class="country-nav" aria-label="{COUNTRY_NAV[lang]}"><ul>{links}</ul></nav>')
    for c in codes:
        info = COUNTRIES[c]
        body = cards(lang, section, c)
        if body:
            inner = f'          <div class="cards">\n{body}\n          </div>'
        else:
            inner = f'          <p class="section__intro country__soon">{SOON[lang].format(name=info[lang])}</p>'
        parts.append(f'        <section class="country" id="{info["id"]}" aria-labelledby="{info["id"]}-t">\n'
                     f'          <h2 id="{info["id"]}-t">{info[lang]}</h2>\n{inner}\n        </section>')
    return "\n".join(parts)


# ---------------- Contenido en español ----------------

def es_pages() -> dict:
    lang = "es"
    pages = {}

    pages["home"] = ("E-THINKCR · Cuentos de Costa Rica para pintar y aprender",
                     "Cuentos bilingües de Costa Rica para pintar en pantalla o imprimir, y guías de viaje para adultos. Hecho en Costa Rica.",
                     f"""    <section class="hero">
      <div class="container">
        <div>
          <h1>Cuentos de Costa Rica para pintar, aprender y compartir</h1>
          <p class="hero__lead">En E-THINKCR creamos material digital original y bilingüe (español e inglés) inspirado en las leyendas, los animales y las tradiciones de Costa Rica.</p>
          <div class="btn-row">
            <a class="btn btn--primary" href="{url(lang, "kids")}">Ver los cuentos</a>
            <a class="btn btn--ghost" href="{url(lang, "nosotros")}">Conocer la marca</a>
          </div>
        </div>
        <img class="hero__art" src="/assets/img/logo-kids.webp" alt="E-Thinkcr for Kids: dos lápices de colores y una estrella" width="320" height="320">
      </div>
    </section>
    <section class="container" aria-labelledby="elegir">
      <h2 id="elegir">¿Para quién busca?</h2>
      <div class="paths">
        <a class="path path--kids" href="{url(lang, "kids")}">
          <img src="/assets/img/pack-tradiciones.webp" alt="Ilustraciones de Tradiciones Ticas para colorear" width="800" height="450">
          <div class="path__body">
            <span class="path__label">Para niños</span>
            <h3>E-Thinkcr for Kids</h3>
            <p>Cuentos para pintar en pantalla o imprimir, con voz en español e inglés. Para niños de 3 a 9 años.</p>
          </div>
        </a>
        <a class="path path--travels" href="{url(lang, "viajes")}">
          <img src="/assets/img/fortuna.webp" alt="Portada de la guía de La Fortuna y el Volcán Arenal" width="800" height="450">
          <div class="path__body">
            <span class="path__label">Para adultos</span>
            <h3>E-Think Travels · Sección Adultos</h3>
            <p>Guías interactivas y bilingües para planear su viaje por Costa Rica.</p>
          </div>
        </a>
      </div>
    </section>
    <section class="section section--alt" aria-labelledby="confianza">
      <div class="container">
        <h2 id="confianza">Por qué las familias confían en nosotros</h2>
        <ul class="features">
          <li><strong>Hecho en Costa Rica</strong>Historias, personajes e ilustraciones originales, inspirados en nuestra cultura.</li>
          <li><strong>Bilingüe</strong>Cada cuento se puede leer y escuchar en español y en inglés.</li>
          <li><strong>Sin datos de niños</strong>Nuestros cuentos no piden registro y no recopilan datos de los niños.</li>
          <li><strong>Compra segura</strong>El pago lo procesa Gumroad. Nosotros nunca vemos los datos de su tarjeta.</li>
        </ul>
      </div>
    </section>""")

    pages["kids"] = ("E-Thinkcr for Kids · Cuentos para pintar en español e inglés",
                     "Cuentos de Costa Rica para pintar en pantalla o imprimir, con voz en español e inglés, stickers y diploma. Para niños de 3 a 9 años.",
                     f"""    <section class="section section--kids">
      <div class="container">
        <span class="audience-note">Para familias con niños de 3 a 9 años</span>
        <h1>E-Thinkcr for Kids</h1>
        <p class="section__intro">Cuentos de Costa Rica, y pronto de México y Estados Unidos, para pintar con el dedo en la pantalla o imprimir y colorear a mano. Cada cuento trae voz en español y en inglés, para que los niños aprendan los dos idiomas mientras juegan.</p>
        <ul class="features">
          <li><strong>Dos versiones</strong>Pequeños (3 a 5 años): no necesitan leer, una voz narra cada página. Lectores (6 a 9 años): cuento más largo con misiones de colores.</li>
          <li><strong>Voz ES + EN</strong>Un botón cambia el texto y la voz entre español e inglés.</li>
          <li><strong>Stickers y diploma</strong>Al terminar, el niño o la niña recibe su diploma con su nombre.</li>
          <li><strong>Para imprimir</strong>Cada página se puede imprimir en blanco o como quedó pintada.</li>
        </ul>
        <p class="section__intro">Funciona en computadora, tablet o celular, sin instalar nada y sin internet. Empiece por el cuento gratis.</p>
{country_sections(lang, "kids")}
      </div>
    </section>""")

    pages["viajes"] = ("E-Think Travels · Guías bilingües de Costa Rica para adultos",
                       "E-Think Travels, Sección Adultos: guías interactivas y bilingües para planear su viaje por Costa Rica, con historias del lugar.",
                       f"""    <section class="section section--travels">
      <div class="container">
        <span class="audience-note">Sección Adultos · contenido para personas adultas</span>
        <h1>E-Think Travels · Sección Adultos</h1>
        <p class="section__intro">Guías interactivas para planear su viaje por Costa Rica. Cada guía combina historias del lugar, datos prácticos y vocabulario en español e inglés, para que disfrute el destino y aprenda el idioma al mismo tiempo.</p>
        <p class="section__intro">Primer destino: La Fortuna y el Volcán Arenal. Pruebe la demo gratis antes de comprar.</p>
{country_sections(lang, "travels")}
      </div>
    </section>""")

    pages["nosotros"] = ("Nosotros · E-THINKCR",
                         "E-THINKCR crea material digital original y bilingüe inspirado en la cultura de Costa Rica. Conozca nuestros valores.",
                         """    <section class="section">
      <div class="container prose">
        <h1>Quiénes somos</h1>
        <p>E-THINKCR es una marca costarricense que crea material digital original para aprender jugando. Nacimos con una idea sencilla: que los niños conozcan las leyendas, los animales y las tradiciones de Costa Rica, y que de paso aprendan inglés y español.</p>
        <h2>Lo que hacemos</h2>
        <ul>
          <li><strong>E-Thinkcr for Kids:</strong> cuentos para pintar en pantalla o imprimir, con voz en los dos idiomas.</li>
          <li><strong>E-Think Travels:</strong> guías bilingües para adultos que quieren conocer Costa Rica.</li>
        </ul>
        <h2>Nuestros valores</h2>
        <ul>
          <li><strong>Contenido original:</strong> los personajes, los textos y las ilustraciones son nuestros. Las leyendas tradicionales son de dominio público y las contamos a nuestra manera.</li>
          <li><strong>Cultura costarricense:</strong> queremos que las historias de nuestro país lleguen a más familias, aquí y en el extranjero.</li>
          <li><strong>Privacidad de los niños:</strong> no pedimos registro ni recopilamos datos de los niños.</li>
          <li><strong>Compartir:</strong> compartimos una parte de nuestras ventas futuras con comunidades.</li>
        </ul>
      </div>
    </section>""")

    pages["contacto"] = ("Contacto · E-THINKCR",
                         "Escríbanos para consultas sobre los cuentos, las guías o colaboraciones con E-THINKCR.",
                         f"""    <section class="section">
      <div class="container prose">
        <h1>Contacto</h1>
        <p>¿Tiene una consulta sobre un cuento, una guía o una posible colaboración? Escríbanos y le responderemos lo antes posible.</p>
        <p><a class="btn btn--primary" href="mailto:{EMAIL}">{EMAIL}</a></p>
        <h2>Encuéntrenos también en</h2>
        <ul class="social">
{"".join(f"          <li>{ext(s['url'], s['name'], 'btn btn--ghost')}</li>" + chr(10) for s in CFG["social"])}        </ul>
        <p class="note">Por seguridad, este sitio no tiene formularios. Solo usamos el correo electrónico.</p>
      </div>
    </section>""")

    pages["privacidad"] = ("Política de privacidad · E-THINKCR",
                           "Cómo E-THINKCR protege su privacidad: sin cookies, sin rastreo y sin datos de niños.",
                           f"""    <section class="section">
      <div class="container prose">
        <h1>Política de privacidad</h1>
        <p><strong>Última actualización:</strong> 5 de diciembre de 2026.</p>
        <p>En E-THINKCR respetamos su privacidad y la de su familia. Esta política explica qué datos tratamos y cuáles no, de acuerdo con la Ley 8968 de Protección de la Persona frente al Tratamiento de sus Datos Personales de Costa Rica.</p>
        <h2>Responsable</h2>
        <p>El responsable de este sitio es E-THINKCR. Para cualquier consulta sobre privacidad, escriba a <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
        <h2>Lo que este sitio no hace</h2>
        <ul>
          <li>Este sitio no usa cookies.</li>
          <li>No usa analítica de rastreo, píxeles de redes sociales ni publicidad.</li>
          <li>No tiene formularios ni cuentas de usuario.</li>
          <li>No vendemos ni compartimos datos personales.</li>
        </ul>
        <h2>Datos técnicos del servidor</h2>
        <p>El sitio está alojado en Cloudflare. Como cualquier servidor web, Cloudflare procesa datos técnicos de cada visita (por ejemplo, la dirección IP y el tipo de navegador) para entregar las páginas y proteger el sitio contra ataques. Nosotros no usamos esos datos para identificar a nadie.</p>
        <h2>Correos electrónicos</h2>
        <p>Si nos escribe, usamos su dirección de correo y lo que nos cuente solo para responderle. No lo agregamos a listas de correo sin su permiso.</p>
        <h2>Compras</h2>
        <p>Las compras se hacen en Gumroad, que procesa el pago y la entrega del producto. Gumroad trata sus datos según su propia <a href="https://gumroad.com/privacy" rel="noopener noreferrer">política de privacidad</a>. Nosotros nunca vemos los datos de su tarjeta.</p>
        <h2>Niños</h2>
        <p>Los cuentos de E-Thinkcr for Kids están pensados para niños, pero no recopilamos datos de niños: los cuentos no piden registro y funcionan sin internet. Este sitio no está diseñado para que los niños nos envíen información. En línea con la ley COPPA de Estados Unidos, si usted es madre, padre o encargado y cree que un menor nos envió datos personales, escríbanos y los eliminaremos.</p>
        <h2>Sus derechos</h2>
        <p>Usted puede pedir en cualquier momento el acceso, la rectificación o la supresión de los datos personales que tengamos sobre usted (por ejemplo, un correo que nos haya enviado). Escriba a <a href="mailto:{EMAIL}">{EMAIL}</a> y le responderemos dentro de los plazos de la Ley 8968.</p>
        <h2>Enlaces a otros sitios</h2>
        <p>Este sitio enlaza a Gumroad y a nuestras redes sociales. Esos sitios tienen sus propias políticas de privacidad.</p>
        <h2>Cambios</h2>
        <p>Si cambiamos esta política, publicaremos la nueva versión aquí con su fecha de actualización.</p>
      </div>
    </section>""")

    pages["terminos"] = ("Términos de uso · E-THINKCR",
                         "Términos de uso del sitio y de los productos digitales de E-THINKCR.",
                         f"""    <section class="section">
      <div class="container prose">
        <h1>Términos de uso</h1>
        <p><strong>Última actualización:</strong> 5 de diciembre de 2026.</p>
        <p>Al usar este sitio o los productos de E-THINKCR, usted acepta estos términos.</p>
        <h2>Licencia de uso</h2>
        <p>Cada producto se vende con una licencia de uso personal y familiar: puede usarlo e imprimirlo en su casa, para su familia, todas las veces que quiera. No está permitido revenderlo, compartir los archivos con otras personas ni subirlos a internet. Para usar los productos en un aula, una escuela u otra institución, escríbanos.</p>
        <h2>Propiedad intelectual</h2>
        <p>© E-THINKCR. Todos los derechos reservados. Los personajes, los textos, las ilustraciones, los logos y las marcas E-THINKCR, E-Thinkcr for Kids y E-Think Travels pertenecen a E-THINKCR. Las leyendas tradicionales de Costa Rica son de dominio público; nuestras versiones, adaptaciones e ilustraciones son obra original de E-THINKCR.</p>
        <h2>Compras y reembolsos</h2>
        <p>Las compras se hacen en Gumroad. El precio, la forma de entrega y las condiciones de reembolso de cada producto son las que aparecen en su página de Gumroad en el momento de la compra.</p>
        <h2>Aviso para padres</h2>
        <p>Los cuentos de E-Thinkcr for Kids son para niños de 3 a 9 años y recomendamos usarlos con el acompañamiento de un adulto. Los cuentos no piden registro ni datos. La sección E-Think Travels es para personas adultas.</p>
        <h2>Guías de viaje</h2>
        <p>Las guías de E-Think Travels son informativas. Horarios, precios, accesos y condiciones de los lugares pueden cambiar: confírmelos con fuentes oficiales antes de viajar.</p>
        <h2>Enlaces a otros sitios</h2>
        <p>No somos responsables del contenido ni de las prácticas de los sitios a los que enlazamos.</p>
        <h2>Responsabilidad</h2>
        <p>Hacemos nuestro mejor esfuerzo para que el contenido sea correcto y funcione bien, pero el sitio y los productos se ofrecen tal como están, en la medida que lo permita la ley.</p>
        <h2>Ley aplicable</h2>
        <p>Estos términos se rigen por las leyes de la República de Costa Rica.</p>
        <h2>Contacto</h2>
        <p>Consultas sobre estos términos: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
      </div>
    </section>""")

    pages["404"] = ("Página no encontrada · E-THINKCR",
                    "La página que busca no existe.",
                    f"""    <section class="section">
      <div class="container prose">
        <h1>No encontramos esa página</h1>
        <p>Puede que el enlace esté mal escrito o que la página ya no exista.</p>
        <p><a class="btn btn--primary" href="{url(lang, "home")}">Volver al inicio</a></p>
      </div>
    </section>""")
    return pages


# ---------------- Contenido en inglés ----------------

def en_pages() -> dict:
    lang = "en"
    pages = {}

    pages["home"] = ("E-THINKCR · Costa Rican stories to color and learn",
                     "Bilingual Costa Rican stories to color on screen or print, plus travel guides for adults. Made in Costa Rica.",
                     f"""    <section class="hero">
      <div class="container">
        <div>
          <h1>Costa Rican stories to color, learn and share</h1>
          <p class="hero__lead">At E-THINKCR we create original, bilingual (English and Spanish) digital books inspired by the legends, animals and traditions of Costa Rica.</p>
          <div class="btn-row">
            <a class="btn btn--primary" href="{url(lang, "kids")}">See the stories</a>
            <a class="btn btn--ghost" href="{url(lang, "nosotros")}">About the brand</a>
          </div>
        </div>
        <img class="hero__art" src="/assets/img/logo-kids.webp" alt="E-Thinkcr for Kids: two colored pencils and a star" width="320" height="320">
      </div>
    </section>
    <section class="container" aria-labelledby="choose">
      <h2 id="choose">Who are you looking for?</h2>
      <div class="paths">
        <a class="path path--kids" href="{url(lang, "kids")}">
          <img src="/assets/img/pack-tradiciones.webp" alt="Tico Traditions coloring illustrations" width="800" height="450">
          <div class="path__body">
            <span class="path__label">For kids</span>
            <h3>E-Thinkcr for Kids</h3>
            <p>Stories to color on screen or print, with narration in English and Spanish. For children ages 3 to 9.</p>
          </div>
        </a>
        <a class="path path--travels" href="{url(lang, "viajes")}">
          <img src="/assets/img/fortuna.webp" alt="Cover of the La Fortuna and Arenal Volcano guide" width="800" height="450">
          <div class="path__body">
            <span class="path__label">For adults</span>
            <h3>E-Think Travels · Adult Section</h3>
            <p>Interactive, bilingual guides to plan your trip around Costa Rica.</p>
          </div>
        </a>
      </div>
    </section>
    <section class="section section--alt" aria-labelledby="trust">
      <div class="container">
        <h2 id="trust">Why families trust us</h2>
        <ul class="features">
          <li><strong>Made in Costa Rica</strong>Original stories, characters and illustrations inspired by our culture.</li>
          <li><strong>Bilingual</strong>Every story can be read and heard in English and Spanish.</li>
          <li><strong>No children's data</strong>Our stories need no sign-up and collect no data from children.</li>
          <li><strong>Secure checkout</strong>Payments are processed by Gumroad. We never see your card details.</li>
        </ul>
      </div>
    </section>""")

    pages["kids"] = ("E-Thinkcr for Kids · Coloring stories in English and Spanish",
                     "Costa Rican stories to color on screen or print, with English and Spanish narration, stickers and a diploma. For kids ages 3 to 9.",
                     f"""    <section class="section section--kids">
      <div class="container">
        <span class="audience-note">For families with children ages 3 to 9</span>
        <h1>E-Thinkcr for Kids</h1>
        <p class="section__intro">Stories from Costa Rica, and soon from Mexico and the United States, to color with a finger on screen, or print and color by hand. Every story is narrated in English and Spanish, so children learn both languages while they play.</p>
        <ul class="features">
          <li><strong>Two versions</strong>Little ones (ages 3–5): no reading needed, a voice reads every page. Readers (ages 6–9): a longer story with color missions.</li>
          <li><strong>EN + ES voice</strong>One button switches the text and narration between English and Spanish.</li>
          <li><strong>Stickers and diploma</strong>At the end, your child gets a diploma with their name.</li>
          <li><strong>Printable</strong>Print any page blank or as it was colored.</li>
        </ul>
        <p class="section__intro">Works on a computer, tablet or phone. Nothing to install and no internet needed. Start with the free story.</p>
{country_sections(lang, "kids")}
      </div>
    </section>""")

    pages["viajes"] = ("E-Think Travels · Bilingual Costa Rica guides for adults",
                       "E-Think Travels, Adult Section: interactive, bilingual guides to plan your trip around Costa Rica, with local stories.",
                       f"""    <section class="section section--travels">
      <div class="container">
        <span class="audience-note">Adult Section · content for adults</span>
        <h1>E-Think Travels · Adult Section</h1>
        <p class="section__intro">Interactive guides to plan your trip around Costa Rica. Each guide combines local stories, practical tips and vocabulary in English and Spanish, so you can enjoy the destination and learn the language at the same time.</p>
        <p class="section__intro">First destination: La Fortuna and Arenal Volcano. Try the free demo before you buy.</p>
{country_sections(lang, "travels")}
      </div>
    </section>""")

    pages["nosotros"] = ("About us · E-THINKCR",
                         "E-THINKCR creates original, bilingual digital content inspired by Costa Rican culture. Learn about our values.",
                         """    <section class="section">
      <div class="container prose">
        <h1>About us</h1>
        <p>E-THINKCR is a Costa Rican brand that creates original digital content for learning through play. We started with a simple idea: help children discover the legends, animals and traditions of Costa Rica, and learn English and Spanish along the way.</p>
        <h2>What we make</h2>
        <ul>
          <li><strong>E-Thinkcr for Kids:</strong> stories to color on screen or print, narrated in both languages.</li>
          <li><strong>E-Think Travels:</strong> bilingual guides for adults who want to discover Costa Rica.</li>
        </ul>
        <h2>Our values</h2>
        <ul>
          <li><strong>Original content:</strong> the characters, texts and illustrations are ours. Traditional legends are in the public domain, and we retell them in our own way.</li>
          <li><strong>Costa Rican culture:</strong> we want our country's stories to reach more families, at home and abroad.</li>
          <li><strong>Children's privacy:</strong> we require no sign-up and collect no data from children.</li>
          <li><strong>Giving back:</strong> we share a portion of our future sales with communities.</li>
        </ul>
      </div>
    </section>""")

    pages["contacto"] = ("Contact · E-THINKCR",
                         "Write to us with questions about the stories, the guides or collaborations with E-THINKCR.",
                         f"""    <section class="section">
      <div class="container prose">
        <h1>Contact</h1>
        <p>Have a question about a story, a guide or a possible collaboration? Write to us and we will reply as soon as we can.</p>
        <p><a class="btn btn--primary" href="mailto:{EMAIL}">{EMAIL}</a></p>
        <h2>Find us on</h2>
        <ul class="social">
{"".join(f"          <li>{ext(s['url'], s['name'], 'btn btn--ghost')}</li>" + chr(10) for s in CFG["social"])}        </ul>
        <p class="note">For security, this site has no forms. We only use email.</p>
      </div>
    </section>""")

    pages["privacidad"] = ("Privacy policy · E-THINKCR",
                           "How E-THINKCR protects your privacy: no cookies, no tracking and no children's data.",
                           f"""    <section class="section">
      <div class="container prose">
        <h1>Privacy policy</h1>
        <p><strong>Last updated:</strong> December 5, 2026.</p>
        <p>At E-THINKCR we respect your privacy and your family's. This policy explains what data we do and do not process, in line with Costa Rica's Law 8968 on the Protection of Individuals with regard to the Processing of their Personal Data.</p>
        <h2>Data controller</h2>
        <p>This site is operated by E-THINKCR. For any privacy question, write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
        <h2>What this site does not do</h2>
        <ul>
          <li>This site uses no cookies.</li>
          <li>It uses no tracking analytics, social media pixels or advertising.</li>
          <li>It has no forms and no user accounts.</li>
          <li>We do not sell or share personal data.</li>
        </ul>
        <h2>Technical server data</h2>
        <p>The site is hosted by Cloudflare. Like any web server, Cloudflare processes technical data for each visit (such as IP address and browser type) to deliver pages and protect the site from attacks. We do not use that data to identify anyone.</p>
        <h2>Emails</h2>
        <p>If you write to us, we use your email address and message only to reply. We will not add you to any mailing list without your permission.</p>
        <h2>Purchases</h2>
        <p>Purchases are made on Gumroad, which processes payment and product delivery. Gumroad handles your data under its own <a href="https://gumroad.com/privacy" rel="noopener noreferrer">privacy policy</a>. We never see your card details.</p>
        <h2>Children</h2>
        <p>E-Thinkcr for Kids stories are made for children, but we do not collect data from children: the stories need no sign-up and work offline. This site is not designed for children to send us information. In line with the U.S. COPPA law, if you are a parent or guardian and believe a child has sent us personal data, write to us and we will delete it.</p>
        <h2>Your rights</h2>
        <p>You may request access to, rectification of or deletion of any personal data we hold about you (for example, an email you sent us) at any time. Write to <a href="mailto:{EMAIL}">{EMAIL}</a> and we will reply within the time limits set by Law 8968.</p>
        <h2>Links to other sites</h2>
        <p>This site links to Gumroad and to our social media. Those sites have their own privacy policies.</p>
        <h2>Changes</h2>
        <p>If we change this policy, we will publish the new version here with its update date.</p>
      </div>
    </section>""")

    pages["terminos"] = ("Terms of use · E-THINKCR",
                         "Terms of use for the E-THINKCR website and digital products.",
                         f"""    <section class="section">
      <div class="container prose">
        <h1>Terms of use</h1>
        <p><strong>Last updated:</strong> December 5, 2026.</p>
        <p>By using this site or E-THINKCR products, you agree to these terms.</p>
        <h2>License</h2>
        <p>Each product is sold with a license for personal and family use: you may use and print it at home, for your family, as many times as you like. You may not resell it, share the files with others or upload them to the internet. To use our products in a classroom, school or other institution, write to us.</p>
        <h2>Intellectual property</h2>
        <p>© E-THINKCR. All rights reserved. The characters, texts, illustrations, logos and the E-THINKCR, E-Thinkcr for Kids and E-Think Travels brands belong to E-THINKCR. Traditional Costa Rican legends are in the public domain; our versions, adaptations and illustrations are original works by E-THINKCR.</p>
        <h2>Purchases and refunds</h2>
        <p>Purchases are made on Gumroad. Each product's price, delivery method and refund conditions are those shown on its Gumroad page at the time of purchase.</p>
        <h2>Note for parents</h2>
        <p>E-Thinkcr for Kids stories are for children ages 3 to 9, and we recommend using them with an adult. The stories need no sign-up and ask for no data. The E-Think Travels section is for adults.</p>
        <h2>Travel guides</h2>
        <p>E-Think Travels guides are for information only. Opening hours, prices, access and conditions at each place may change: confirm them with official sources before you travel.</p>
        <h2>Links to other sites</h2>
        <p>We are not responsible for the content or practices of the sites we link to.</p>
        <h2>Liability</h2>
        <p>We do our best to keep our content accurate and working well, but the site and products are provided as is, to the extent permitted by law.</p>
        <h2>Governing law</h2>
        <p>These terms are governed by the laws of the Republic of Costa Rica.</p>
        <h2>Contact</h2>
        <p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
      </div>
    </section>""")

    pages["404"] = ("Page not found · E-THINKCR",
                    "The page you are looking for does not exist.",
                    f"""    <section class="section">
      <div class="container prose">
        <h1>We couldn't find that page</h1>
        <p>The link may be mistyped, or the page may no longer exist.</p>
        <p><a class="btn btn--primary" href="{url(lang, "home")}">Back to home</a></p>
      </div>
    </section>""")
    return pages


CONTENT = {"es": es_pages, "en": en_pages}


def sitemap() -> str:
    rows = []
    for key in ROUTES:
        if key == "404":
            continue
        es_url, en_url = BASE + url("es", key), BASE + url("en", key)
        alts = (f'    <xhtml:link rel="alternate" hreflang="es" href="{es_url}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="en" href="{en_url}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{es_url}"/>\n')
        for loc in (es_url, en_url):
            rows.append(f"  <url>\n    <loc>{loc}</loc>\n{alts}  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")


def main() -> None:
    (SITE / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    for lang in LANGS:
        for key, (title, desc, main_html) in CONTENT[lang]().items():
            out = SITE / ROUTES[key] if lang == "es" else SITE / "en" / ROUTES[key]
            out.parent.mkdir(parents=True, exist_ok=True)
            robots = "noindex" if key == "404" else ""
            out.write_text(layout(lang, key, title, desc, main_html, robots), encoding="utf-8")
            print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
