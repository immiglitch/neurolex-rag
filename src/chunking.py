"""Étape 3a : découpage des documents en passages avec chevauchement.

Usage :  python -m src.chunking --size 500 --overlap 100 --show 3
Sortie : data/chunks/chunks_s500_o100.json
"""
import argparse
import json
import random
import re
from pathlib import Path
from statistics import mean

# fin de phrase suivie d'une majuscule, d'un chiffre, d'un guillemet ou d'une puce
SENT_RE = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÀ-ÖØ-Þ0-9«“\"(•\-])")
MIN_CHARS = 30  # en dessous, un passage n'est que du bruit (titre isolé, etc.)


def load_docs(processed_dir):
    docs = []
    for f in sorted(Path(processed_dir).glob("*.json")):
        if f.name.startswith("_"):  # _corpus_report.json
            continue
        docs.append(json.loads(f.read_text(encoding="utf-8")))
    return docs


def _split_long(unit, size):
    """Coupe une phrase plus longue que `size` aux espaces (jamais au milieu d'un mot)."""
    out, cur = [], ""
    for w in unit.split():
        if cur and len(cur) + 1 + len(w) > size:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        out.append(cur)
    return out


def to_units(text, size):
    """Texte -> liste de (phrase, titre de section courant, est_un_titre)."""
    units, section = [], None
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            section = line.lstrip("# ").strip()
            units.append((section, section, True))
            continue
        for sent in SENT_RE.split(line):
            sent = sent.strip()
            if not sent:
                continue
            for part in (_split_long(sent, size) if len(sent) > size else [sent]):
                units.append((part, section, False))
    return units


def pack(units, size, overlap):
    """Assemble les phrases en passages <= size (environ), avec chevauchement de
    `overlap` caractères : la fin d'un passage est reprise au début du suivant.
    Un titre ne reste jamais seul en fin de passage : il passe au passage suivant."""
    chunks, cur, cur_len, n_over = [], [], 0, 0

    def emit():
        body = cur[n_over:] or cur
        chunks.append((" ".join(u[0] for u in cur), body[0][1]))

    for unit in units:
        if cur and cur_len + len(unit[0]) + 1 > size:
            carry = []
            while len(cur) > 1 and cur[-1][2]:
                carry.insert(0, cur.pop())
            emit()
            keep, length = [], 0
            for u in reversed(cur):
                if length + len(u[0]) + 1 > overlap:
                    break
                keep.insert(0, u)
                length += len(u[0]) + 1
            cur = keep + carry
            n_over = len(keep)
            cur_len = sum(len(u[0]) + 1 for u in cur)
        cur.append(unit)
        cur_len += len(unit[0]) + 1
    if cur:
        emit()
    return chunks


def pack_words(text, size, overlap):
    """Découpe en mots, privilégie les fins de phrase et conserve le chevauchement.
    Une phrase trop longue est coupée entre deux mots. Aucun mélange de pages.
    Les mots sont comptés avec split() (séparation par espaces).
    """
    if not 0 <= overlap < size:
        raise ValueError("Il faut 0 <= overlap < size")
    words, sections, ends = [], [], set()
    section = None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            section = line.lstrip("# ").strip()
            parts = [section]
        else:
            parts = SENT_RE.split(line)
        for part in parts:
            ws = part.split()
            if not ws:
                continue
            words.extend(ws)
            sections.extend([section] * len(ws))
            if not line.startswith("#"):
                ends.add(len(words))
    start = 0
    while start < len(words):
        limit = min(start + size, len(words))
        end = limit
        if limit < len(words):
            # Cherche une fin de phrase dans la seconde moitié du passage.
            lower = start + max(overlap + 1, size // 2)
            end = next((i for i in range(limit, lower - 1, -1) if i in ends), limit)
        yield " ".join(words[start:end]), sections[start]
        if end == len(words):
            break
        start = end - overlap


def chunk_filename(size, overlap, unit="chars"):
    suffix = "_words" if unit == "words" else ""
    return f"chunks_s{size}_o{overlap}{suffix}.json"


def chunk_document(doc, size, overlap, unit="chars"):
    """Un passage ne chevauche jamais deux pages : la citation (fichier, page) reste exacte."""
    out = []
    for page in doc["pages"]:
        pno = page["page"]
        passages = (pack_words(page["text"], size, overlap) if unit == "words"
                    else pack(to_units(page["text"], size), size, overlap))
        for i, (text, section) in enumerate(passages):
            if unit == "chars" and len(text) < MIN_CHARS:
                continue
            out.append({
                "chunk_id": f"{doc['doc_id']}::p{pno if pno is not None else 0}::{i:03d}",
                "doc_id": doc["doc_id"],
                "source_file": doc["source_file"],
                "format": doc["format"],
                "title": doc.get("title"),
                "page": pno,
                "section": section,
                "text": text,
                "n_chars": len(text),
                "n_words": len(text.split()),
            })
    return out


def chunk_corpus(docs, size, overlap, unit="chars"):
    if not 0 <= overlap < size:
        raise ValueError("Il faut 0 <= overlap < size")
    chunks = []
    for d in docs:
        chunks.extend(chunk_document(d, size, overlap, unit))
    return chunks


def stats(chunks):
    lens = [c["n_chars"] for c in chunks]
    by_fmt = {}
    for c in chunks:
        by_fmt[c["format"]] = by_fmt.get(c["format"], 0) + 1
    return {"n_chunks": len(chunks), "mean_chars": round(mean(lens)) if lens else 0,
            "min_chars": min(lens, default=0), "max_chars": max(lens, default=0),
            "mean_words": round(mean([c["n_words"] for c in chunks])) if chunks else 0,
            "max_words": max((c["n_words"] for c in chunks), default=0),
            "by_format": by_fmt}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--processed", default="data/processed", type=Path)
    ap.add_argument("--out", default="data/chunks", type=Path)
    ap.add_argument("--unit", choices=["chars", "words"], default="chars")
    ap.add_argument("--size", type=int)
    ap.add_argument("--overlap", type=int)
    ap.add_argument("--show", default=0, type=int, help="affiche N passages au hasard")
    a = ap.parse_args()

    a.size = a.size if a.size is not None else (100 if a.unit == "words" else 500)
    a.overlap = a.overlap if a.overlap is not None else int(a.size * 0.2)
    chunks = chunk_corpus(load_docs(a.processed), a.size, a.overlap, a.unit)
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / chunk_filename(a.size, a.overlap, a.unit)
    path.write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{path} : {stats(chunks)}")
    for c in random.sample(chunks, min(a.show, len(chunks))):
        print(f"\n--- {c['source_file']} | page {c['page']} | section : {c['section']}")
        print(c["text"])


if __name__ == "__main__":
    main()
