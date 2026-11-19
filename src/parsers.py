"""Parsers : un par format (PDF, HTML, DOCX, TXT).

Chaque parseur renvoie : {"title": str|None, "pages": [{"page": int|None, "text": str}], "meta": {...}}
"""
import re
from pathlib import Path

import pdfplumber
from bs4 import BeautifulSoup
from charset_normalizer import from_bytes
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

try:
    import trafilatura
except ImportError:  # repli automatique sur BeautifulSoup
    trafilatura = None


# ───────────────────────── Utilitaires ─────────────────────────
def decode_bytes(raw: bytes) -> str:
    """Décode des octets en texte : UTF-8 d'abord, détection d'encodage sinon."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        best = from_bytes(raw).best()
        if best is not None:
            return str(best)
        return raw.decode("cp1252", errors="replace")


def read_text_auto(path: Path) -> str:
    return decode_bytes(Path(path).read_bytes())


# ───────────────────────── TXT ─────────────────────────
def parse_txt(path: Path) -> dict:
    return {"title": None, "pages": [{"page": None, "text": read_text_auto(path)}], "meta": {}}


# ───────────────────────── PDF ─────────────────────────
def parse_pdf(path: Path) -> dict:
    """Extrait le texte page par page (le n° de page servira aux citations)."""
    pages = []
    with pdfplumber.open(path) as pdf:
        info = pdf.metadata or {}
        for i, page in enumerate(pdf.pages, start=1):
            pages.append({"page": i, "text": page.extract_text() or ""})
    title = (info.get("Title") or "").strip() or None
    return {"title": title, "pages": pages, "meta": {"extractor": "pdfplumber"}}


# ───────────────────────── HTML ─────────────────────────
NOISE_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "aside",
              "form", "iframe", "svg", "button", "figure"]
MIN_CHARS = 200  # en dessous, on considère que trafilatura a échoué


def _html_with_trafilatura(html: str):
    kwargs = dict(include_tables=True, include_comments=False, include_links=False,
                  favor_recall=True)
    try:
        return trafilatura.extract(html, output_format="markdown", **kwargs)
    except (TypeError, ValueError):  # ancienne version sans sortie markdown
        return trafilatura.extract(html, **kwargs)


def _html_with_bs4(soup: BeautifulSoup) -> str:
    for tag in soup(NOISE_TAGS):
        tag.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    root = (soup.find("main") or soup.find("article")
            or soup.find(attrs={"role": "main"}) or soup.body or soup)
    blocks = []
    for el in root.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "tr"]):
        if el.name == "p" and el.find_parent(["li", "td", "th"]):
            continue
        if el.name == "li" and el.find("li"):
            continue
        if el.name == "tr":
            cells = [re.sub(r"\s+", " ", c.get_text()).strip() for c in el.find_all(["td", "th"])]
            text = " | ".join(c for c in cells if c)
        else:
            text = re.sub(r"\s+", " ", el.get_text()).strip()
        if not text:
            continue
        if el.name.startswith("h"):
            text = "#" * int(el.name[1]) + " " + text
        elif el.name == "li":
            text = "- " + text
        blocks.append(text)
    out = ""
    for i, b in enumerate(blocks):
        if i == 0:
            out = b
        else:
            sep = "\n" if b.startswith("- ") and blocks[i - 1].startswith("- ") else "\n\n"
            out += sep + b
    return out


def parse_html(path: Path) -> dict:
    html = read_text_auto(path)
    soup = BeautifulSoup(html, "html.parser")
    title = None
    if soup.title and soup.title.get_text(strip=True):
        title = soup.title.get_text(strip=True)
    elif soup.find("h1"):
        title = soup.find("h1").get_text(strip=True)

    text, extractor = None, "beautifulsoup"
    if trafilatura is not None:
        text = _html_with_trafilatura(html)
        extractor = "trafilatura"
    if not text or len(text) < MIN_CHARS:
        text, extractor = _html_with_bs4(BeautifulSoup(html, "html.parser")), "beautifulsoup"
    return {"title": title, "pages": [{"page": None, "text": text}],
            "meta": {"extractor": extractor}}


# ───────────────────────── DOCX ─────────────────────────
HEADING_RE = re.compile(r"(?:heading|titre)\s*(\d)", re.I)
URL_RE = re.compile(r"URL source\s*:\s*(https?://\S+)", re.I)


def _paragraph_to_md(p: Paragraph) -> str:
    text = p.text.strip()
    if not text:
        return ""
    style = (p.style.name if p.style is not None else "") or ""
    m = HEADING_RE.search(style)
    if m:
        return "#" * int(m.group(1)) + " " + text
    if style.lower() in ("title", "titre"):
        return "# " + text
    ppr = p._p.pPr
    if style.lower().startswith(("list", "liste")) or (ppr is not None and ppr.numPr is not None):
        return "- " + text
    return text


def _table_to_md(t: Table) -> str:
    return "\n".join(
        " | ".join(re.sub(r"\s+", " ", c.text).strip() for c in row.cells) for row in t.rows)


def parse_docx(path: Path) -> dict:
    doc = Document(path)
    blocks = []
    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            blocks.append(_paragraph_to_md(Paragraph(child, doc)))
        elif tag == "tbl":
            blocks.append(_table_to_md(Table(child, doc)))
    text = "\n\n".join(b for b in blocks if b)

    title = (doc.core_properties.title or "").strip() or None
    if title is None:
        first = next((b for b in blocks if b), "")
        title = first.lstrip("# ").strip() or None

    meta = {"extractor": "python-docx"}
    m = URL_RE.search(text)
    if m:
        meta["source_url"] = m.group(1)
    return {"title": title, "pages": [{"page": None, "text": text}], "meta": meta}


# ───────────────────────── Table de routage ─────────────────────────
# extension -> (nom du format, fonction de parsing)
PARSERS = {
    ".pdf": ("pdf", parse_pdf),
    ".html": ("html", parse_html),
    ".htm": ("html", parse_html),
    ".docx": ("docx", parse_docx),
    ".txt": ("txt", parse_txt),
}