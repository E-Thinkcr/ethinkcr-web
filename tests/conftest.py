"""Utilidades compartidas por los tests del sitio E-THINKCR."""
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = ROOT / "data"
BASE_URL = "https://ethinkcr.pages.dev"


class ParsedPage(HTMLParser):
    """Lee un HTML y guarda lo que los tests necesitan revisar."""

    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.scripts: list[str] = []
        self.links: list[tuple[str, str]] = []  # (href, rel) de <a>
        self.head_links: list[dict] = []  # atributos de <link>
        self.imgs: list[dict] = []
        self.metas: list[dict] = []
        self.srcs: list[str] = []
        self.event_handlers: list[str] = []
        self.forms = 0
        self.lang = None
        self.h1_count = 0
        self.title = ""
        self.hreflangs: dict[str, str] = {}
        self.classes: set[str] = set()
        self.elements: list[tuple[str, dict]] = []
        self._in_title = False
        self._skip = 0
        self._text: list[str] = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        self.elements.append((tag, a))
        for k in a:
            if k.startswith("on"):
                self.event_handlers.append(k)
        self.classes.update(a.get("class", "").split())
        if "src" in a:
            self.srcs.append(a["src"])
        if tag == "script":
            self.scripts.append(a.get("src", "inline"))
        elif tag in ("style",):
            self._skip += 1
        elif tag == "html":
            self.lang = a.get("lang")
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a":
            self.links.append((a.get("href", ""), a.get("rel", "")))
        elif tag == "link":
            self.head_links.append(a)
            if a.get("rel") == "alternate" and a.get("hreflang"):
                self.hreflangs[a["hreflang"]] = a.get("href", "")
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "form":
            self.forms += 1
        elif tag == "title":
            self._in_title = True
        if tag == "script":
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self._skip:
            self._text.append(data)

    @property
    def text(self) -> str:
        return " ".join(" ".join(self._text).split())

    def meta(self, key: str) -> str | None:
        for m in self.metas:
            if m.get("name") == key or m.get("property") == key:
                return m.get("content")
        return None


def all_pages() -> list[Path]:
    return sorted(SITE.rglob("*.html"))


@pytest.fixture
def pages() -> list[Path]:
    found = all_pages()
    assert found, "no hay páginas HTML en site/"
    return found


@pytest.fixture
def parsed():
    cache: dict[Path, ParsedPage] = {}

    def _parse(path: Path) -> ParsedPage:
        if path not in cache:
            cache[path] = ParsedPage(path)
        return cache[path]

    return _parse
