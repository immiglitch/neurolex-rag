"""Étape 4 : indexation locale Chroma et recherche sémantique.

Utilise les fonctions de src.chunking et src.embeddings existantes.
Configuration issue des tests : E5-small, 150 mots, overlap 30.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import json

import chromadb
import numpy as np

from .chunking import chunk_corpus, load_docs, chunk_filename
from .embeddings import embed_chunks, load_model, prefixes

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
CHUNKS_DIR = ROOT / "data" / "chunks"
EMBED_DIR = ROOT / "data" / "embeddings"
CHROMA_DIR = ROOT / "data" / "chroma"
MODEL_NAME = "intfloat/multilingual-e5-small"
CHUNK_SIZE = 150  # mots
OVERLAP = 30  # mots
UNIT = "words"
COLLECTION = "neurolex_sante_mentale_e5_words150"


@lru_cache(maxsize=1)
def embedding_model():
    """Le modèle est chargé une seule fois par processus."""
    return load_model(MODEL_NAME)


def chroma_client():
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def collection_existing():
    """Ne crée pas une collection vide pendant une recherche."""
    return chroma_client().get_collection(COLLECTION)


def index_corpus(reparse: bool = False) -> dict:
    """Recharge les JSON nettoyés, découpe, vectorise et indexe dans Chroma.

    reparse=True : relance le parsing/nettoyage des données de data/raw.
    L'ancienne collection n'est remplacée qu'après la préparation des embeddings.
    """
    if reparse:
        from .pipeline import process_corpus
        report, summary = process_corpus(ROOT / "data" / "raw", PROCESSED_DIR)
        if summary["errors"] or summary["empty"]:
            print("Attention : certains documents n'ont pas pu être extraits.")

    docs = load_docs(PROCESSED_DIR)
    if not docs:
        raise ValueError("Aucun JSON nettoyé. Lance d'abord : python -m src.pipeline")
    chunks = chunk_corpus(docs, CHUNK_SIZE, OVERLAP, UNIT)
    if not chunks:
        raise ValueError("Aucun chunk produit : vérifie le corpus.")

    model = embedding_model()
    vecs, token_info = embed_chunks(
        chunks, MODEL_NAME, model, EMBED_DIR, CHUNK_SIZE, OVERLAP, UNIT
    )
    if len(vecs) != len(chunks):
        raise ValueError("Le nombre de vecteurs et de chunks ne correspond pas.")
    if vecs.shape[1] != 384:
        raise ValueError(f"Dimensions inattendues : {vecs.shape[1]}")

    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
    chunk_path = CHUNKS_DIR / chunk_filename(CHUNK_SIZE, OVERLAP, UNIT)
    chunk_path.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")

    client = chroma_client()
    # Réindexation propre : évite des chunks anciens si le corpus a changé.
    try:
        client.delete_collection(COLLECTION)
    except chromadb.errors.NotFoundError:
        pass
    col = client.get_or_create_collection(
        name=COLLECTION,
        metadata={"hnsw:space": "cosine", "model": MODEL_NAME, "unit": UNIT},
    )
    batch_size = 100
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        vectors = np.asarray(vecs[start : start + batch_size], dtype=np.float32)
        col.upsert(
            ids=[c["chunk_id"] for c in batch],
            embeddings=vectors.tolist(),
            documents=[c["text"] for c in batch],
            metadatas=[{
                "source_file": c["source_file"],
                "page": int(c["page"]) if c["page"] is not None else -1,
                "format": c["format"],
                "doc_id": c["doc_id"],
                "section": c.get("section") or "",
            } for c in batch],
        )
    return {
        "documents": len(docs),
        "chunks_indexed": col.count(),
        "collection": COLLECTION,
        "embedding_model": MODEL_NAME,
        "chunk_size_words": CHUNK_SIZE,
        "overlap_words": OVERLAP,
        "tokens_truncated": token_info["n_truncated"],
        "chroma_path": str(CHROMA_DIR),
    }


def search_passages(question: str, k: int = 5) -> list[dict]:
    question = question.strip()
    if not question:
        raise ValueError("La question ne peut pas être vide.")
    if not 1 <= k <= 10:
        raise ValueError("k doit être compris entre 1 et 10.")
    try:
        col = collection_existing()
    except (ValueError, chromadb.errors.NotFoundError) as exc:
        raise RuntimeError("Base absente : lance d'abord POST /index.") from exc
    if col.count() == 0:
        raise RuntimeError("Collection vide : lance POST /index.")

    model = embedding_model()
    query_prefix = prefixes(MODEL_NAME)[0]
    query_vec = model.encode([query_prefix + question], normalize_embeddings=True)
    # Récupération élargie, puis suppression des répétitions exactes.
    n = min(col.count(), max(5 * k, k))
    found = col.query(
        query_embeddings=np.asarray(query_vec, dtype=np.float32).tolist(),
        n_results=n,
        include=["documents", "metadatas", "distances"],
    )
    output, seen = [], set()
    for ident, txt, meta, distance in zip(
        found["ids"][0], found["documents"][0],
        found["metadatas"][0], found["distances"][0]
    ):
        unique = (meta.get("source_file"), txt.strip())
        if unique in seen:
            continue
        seen.add(unique)
        output.append({
            "chunk_id": ident,
            "text": txt,
            "source_file": meta["source_file"],
            "page": None if meta["page"] == -1 else meta["page"],
            "format": meta["format"],
            "section": meta.get("section") or None,
            "score": round(max(-1.0, min(1.0, 1.0 - float(distance))), 4),
        })
        if len(output) == k:
            break
    return output
