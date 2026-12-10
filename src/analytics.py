"""Statistiques pour la page Analyse de NeuroLex (étape 7)

Source de vérité : un JSON par document dans data/processed, et les chunks
produits par l'étape 3 dans data/chunks
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import json
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
CHUNKS = ROOT / "data" / "chunks"

STOPWORDS = set("""
a à afin ai ainsi alors au aucun aucune aussi autre autres aux avec avoir c ca car ce cela celle celles celui ceux ces cet cette ceux ci comme comment dans de des du dès donc dont elle elles en encore entre est et être été eux fait faire faut fois il ils je la le les leur leurs lui ma mais me même mes moi mon ne ni nos notre nous on ont ou où par pas peu plus pour pourquoi quand que quel quelle quelles quels qui quoi sa sans se ses si son sont sous sur ta te tes toi ton tous tout toute toutes tu un une vos votre vous y d l qu n s t aujourd hui c'est d'après dont lesquelles lequel plusieurs très ne peut seraient selon plus moins notamment également document article page source texte
""".split())


def load_processed(directory: Path = PROCESSED) -> list[dict]:
    """Charge les documents traités, en ignorant les fichiers de rapport."""
    docs = []
    if not directory.exists():
        return docs
    for path in sorted(directory.glob("*.json")):
        if path.name.startswith("_"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, OSError):
            continue
        if isinstance(data, dict) and isinstance(data.get("pages"), list):
            docs.append(data)
    return docs


def format_counts(docs: list[dict]) -> dict[str, int]:
    out: Counter = Counter()
    for doc in docs:
        fmt = str(doc.get("format") or Path(str(doc.get("source_file", ""))).suffix.lstrip(".") or "autre")
        out[fmt.lower()] += 1
    return dict(sorted(out.items()))


def document_text(doc: dict) -> str:
    return " ".join(str(page.get("text") or "") for page in doc.get("pages", []) if isinstance(page, dict))


def normalize_word(word: str) -> str:
    word = unicodedata.normalize("NFKD", word.lower())
    return "".join(c for c in word if not unicodedata.combining(c))


def top_keywords(docs: list[dict], top_n: int = 15) -> list[tuple[str, int]]:
    """Fréquences simples sur l'ensemble des textes nettoyés, hors mots vides."""
    counter: Counter = Counter()
    for doc in docs:
        text = document_text(doc)
        for word in re.findall(r"[A-Za-zÀ-ÿ]{3,}", text):
            w = normalize_word(word)
            if len(w) < 4 or w in STOPWORDS:
                continue
            counter[w] += 1
    return counter.most_common(top_n)


def find_chunks_file(directory: Path = CHUNKS) -> Path | None:
    preferred = directory / "chunks_s150_o30_words.json"
    if preferred.is_file():
        return preferred
    paths = sorted(directory.glob("chunks_*words.json"), key=lambda p: p.stat().st_mtime, reverse=True) if directory.exists() else []
    return paths[0] if paths else None


def load_chunks(path: Path | None = None) -> list[dict]:
    path = path or find_chunks_file()
    if path is None or not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return []
    return [c for c in data if isinstance(c, dict)] if isinstance(data, list) else []


def chunk_word_lengths(chunks: list[dict]) -> list[int]:
    return [int(c.get("n_words") or len(str(c.get("text") or "").split())) for c in chunks]


def corpus_summary(docs: list[dict], chunks: list[dict]) -> dict:
    lengths = chunk_word_lengths(chunks)
    return {
        "n_documents": len(docs),
        "n_chunks": len(chunks),
        "n_formats": len(format_counts(docs)),
        "mean_words_per_chunk": round(sum(lengths) / len(lengths), 1) if lengths else 0,
    }
