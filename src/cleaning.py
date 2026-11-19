"""Nettoyage et normalisation du texte extrait."""
import re
import unicodedata
from collections import Counter

LIGATURES = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"}
INVISIBLES = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\ufeff"), None)
SPACES = dict.fromkeys(map(ord, "\u00a0\u202f\u2009\u2007"), " ")

# Lignes parasites propres à ce corpus (à adapter). Appliquées ligne par ligne.
BOILERPLATE_LINES = [
    re.compile(r"^\*?NeuroLex RAG\s*\|.*$"),
]

PAGE_NUMBER_RE = re.compile(r"^\s*(?:page\s*)?\d{1,4}(?:\s*(?:/|sur|of)\s*\d{1,4})?\s*$", re.I)
BULLET_RE = re.compile(r"^\s*(?:[-•–*▪●◦]|\d+[.)])\s+")
MOJIBAKE_RE = re.compile(r"Ã[\x80-\xbf©¨ª«®¯´¸]|â€[™œ\x9d“”¦]|Â[ \xa0«»°]")


def has_mojibake(text: str) -> bool:
    return bool(MOJIBAKE_RE.search(text))


def fix_mojibake(text: str) -> str:
    """Répare « Ã© » -> « é » (UTF-8 lu à tort en cp1252/latin-1)."""
    if not has_mojibake(text):
        return text
    for enc in ("cp1252", "latin-1"):
        try:
            return text.encode(enc).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
    return text


def _normalize_line(line: str) -> str:
    """Forme comparable d'une ligne (chiffres masqués) pour repérer les répétitions."""
    return re.sub(r"\d+", "#", line.strip().lower())


def strip_repeated_lines(page_texts, zone=2, threshold=0.5, min_pages=3):
    """Supprime en-têtes / pieds de page : lignes (chiffres ignorés) présentes dans
    les `zone` premières ou dernières lignes de plus de `threshold` des pages.
    Supprime aussi les numéros de page isolés en haut/bas de page.
    Retourne (textes nettoyés, liste des lignes supprimées)."""
    n = len(page_texts)
    split = [t.splitlines() for t in page_texts]

    def zones(lines):
        idx = [i for i, l in enumerate(lines) if l.strip()]
        return set(idx[:zone] + idx[-zone:])

    counts = Counter()
    if n >= min_pages:
        for lines in split:
            counts.update({_normalize_line(lines[i]) for i in zones(lines)})
    repeated = {k for k, c in counts.items() if c / n >= threshold and k}

    cleaned, removed = [], Counter()
    for lines in split:
        z = zones(lines)
        edge = sorted(z)
        small_edge = set(edge[:2] + edge[-2:])
        keep = []
        for i, line in enumerate(lines):
            if i in z and _normalize_line(line) in repeated:
                removed[line.strip()] += 1
                continue
            if i in small_edge and PAGE_NUMBER_RE.match(line):
                removed[line.strip()] += 1
                continue
            keep.append(line)
        cleaned.append("\n".join(keep))
    return cleaned, [f"{k}  (x{v})" for k, v in removed.most_common()]


def _merge_paragraph_lines(text: str) -> str:
    """Fusionne les retours à la ligne internes à un paragraphe (PDF, TXT),
    sans toucher aux listes ni aux titres Markdown."""
    out = []
    for para in re.split(r"\n\s*\n", text):
        lines = [l for l in para.split("\n") if l.strip()]
        if any(BULLET_RE.match(l) or l.lstrip().startswith("#") for l in lines):
            out.append("\n".join(lines))
        else:
            out.append(" ".join(l.strip() for l in lines))
    return "\n\n".join(p for p in out if p)


def clean_text(text: str, merge_lines: bool = False) -> str:
    text = fix_mojibake(text)
    text = unicodedata.normalize("NFC", text)
    for lig, rep in LIGATURES.items():
        text = text.replace(lig, rep)
    text = text.translate(INVISIBLES).translate(SPACES)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # mots coupés en fin de ligne : seulement si suivis d'une minuscule
    text = re.sub(r"([a-zà-öø-ÿ])-\n([a-zà-öø-ÿ])", r"\1\2", text)

    lines = [l.rstrip() for l in text.split("\n")]
    lines = [l for l in lines if not any(p.match(l.strip()) for p in BOILERPLATE_LINES)]
    text = "\n".join(lines)

    if merge_lines:
        text = _merge_paragraph_lines(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
