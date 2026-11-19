"""Étape 3b : embeddings locaux, comparaison des tailles de passages, recherche test.

  python -m src.embeddings compare                      # tailles x modèles -> tableau
  python -m src.embeddings build --size 500             # vecteurs + passages sauvegardés
  python -m src.embeddings search "ma question" --size 500
"""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import numpy as np

from .chunking import chunk_corpus, load_docs, stats, chunk_filename

DEFAULT_MODELS = ["paraphrase-multilingual-MiniLM-L12-v2", "intfloat/multilingual-e5-small"]


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return s.lower()


def prefixes(model_name):
    """Les modèles e5 attendent « query: » / « passage: » devant les textes."""
    return ("query: ", "passage: ") if "e5" in model_name.lower() else ("", "")


def load_model(name):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(name)


def token_stats(chunks, model_name, model):
    """Compte les vrais tokens, préfixe et tokens spéciaux compris, sans troncature."""
    pre = prefixes(model_name)[1]
    limit = model.max_seq_length
    lengths = []
    for start in range(0, len(chunks), 128):
        batch = [pre + c["text"] for c in chunks[start:start + 128]]
        ids = model.tokenizer(batch, truncation=False, padding=False,
                              add_special_tokens=True, verbose=False)["input_ids"]
        lengths.extend(map(len, ids))
    count = sum(n > limit for n in lengths)
    return {"token_limit": limit, "max_tokens": max(lengths, default=0),
            "n_truncated": count, "truncated_ratio": count / len(lengths) if lengths else 0.0}


def embed_chunks(chunks, model_name, model, cache_dir, size, overlap, unit="chars"):
    """Vecteurs normalisés et cache séparé pour chaque unité de découpage."""
    if not chunks:
        raise ValueError("Aucun chunk : vérifie data/processed.")
    texts = [c["text"] for c in chunks]
    digest = hashlib.sha1("\n".join(texts).encode("utf-8")).hexdigest()
    suffix = "_words" if unit == "words" else ""
    cache = Path(cache_dir) / f"{slug(model_name)}_s{size}_o{overlap}{suffix}.npz"
    info = token_stats(chunks, model_name, model)
    print(f"  Tokens : max {info['max_tokens']}, limite {info['token_limit']}, "
          f"{info['n_truncated']}/{len(chunks)} chunks tronqués ({info['truncated_ratio']:.1%})")
    if cache.exists():
        with np.load(cache, allow_pickle=False) as data:
            if str(data["digest"]) == digest:
                return data["vecs"], info
    pre = prefixes(model_name)[1]
    vecs = model.encode([pre + t for t in texts], batch_size=32, show_progress_bar=True,
                        normalize_embeddings=True)
    vecs = np.asarray(vecs, dtype=np.float32)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, vecs=vecs, digest=digest)
    return vecs, info


def evaluate(chunks, vecs, model, model_name, questions, k=5):
    """Pour chaque question : rang du premier passage venant du bon document."""
    qpre = prefixes(model_name)[0]
    qv = np.asarray(model.encode([qpre + q["question"] for q in questions],
                                 normalize_embeddings=True), dtype=np.float32)
    sims = qv @ vecs.T
    ranks, page_hits, details = [], 0, []
    n_pages = sum(1 for q in questions if q.get("page") is not None)
    for qi, q in enumerate(questions):
        top = np.argsort(-sims[qi])[:k]
        key = norm(q["source_key"])
        rank = next((r + 1 for r, j in enumerate(top)
                     if key in norm(chunks[j]["source_file"])), None)
        ranks.append(rank)
        if q.get("page") is not None and any(
                key in norm(chunks[j]["source_file"]) and chunks[j]["page"] == q["page"]
                for j in top):
            page_hits += 1
        details.append({"id": q["id"], "rank": rank})
    n = len(questions)
    return {
        "hit@1": sum(r == 1 for r in ranks) / n,
        "hit@3": sum(r is not None and r <= 3 for r in ranks) / n,
        "hit@5": sum(r is not None for r in ranks) / n,
        "mrr": sum(1 / r for r in ranks if r) / n,
        "page@5": f"{page_hits}/{n_pages}",
        "details": details,
    }


def load_questions(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cmd_compare(a):
    docs = load_docs(a.processed)
    questions = load_questions(a.questions)
    rows = []
    for model_name in a.models:
        print(f"\n== Modèle : {model_name}")
        model = load_model(model_name)
        for size in a.sizes:
            overlap = int(size * a.overlap_ratio)
            chunks = chunk_corpus(docs, size, overlap, a.unit)
            print(f"-- taille {size}, chevauchement {overlap} : {len(chunks)} passages")
            vecs, info = embed_chunks(chunks, model_name, model, a.cache, size, overlap, a.unit)
            res = evaluate(chunks, vecs, model, model_name, questions)
            rows.append({"model": model_name, "size": size, "overlap": overlap,
                         "n_chunks": len(chunks), "unit": a.unit, **info, **res})

    print(f"\n{'modèle':42} {'taille':>6} {'passages':>8} {'hit@1':>6} {'hit@3':>6} "
          f"{'hit@5':>6} {'MRR':>5} {'page@5':>7} {'tronques':>9}")
    for r in rows:
        print(f"{r['model'][:42]:42} {r['size']:>6} {r['n_chunks']:>8} {r['hit@1']:>6.0%} "
              f"{r['hit@3']:>6.0%} {r['hit@5']:>6.0%} {r['mrr']:>5.2f} {r['page@5']:>7} {r['truncated_ratio']:>9.1%}")
    out = Path(a.cache) / ("comparison_words.json" if a.unit == "words" else "comparison.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDétail par question (rang du bon document) : {out}")


def cmd_build(a):
    overlap = a.overlap if a.overlap is not None else int(a.size * 0.2)
    chunks = chunk_corpus(load_docs(a.processed), a.size, overlap, a.unit)
    model = load_model(a.model)
    vecs, info = embed_chunks(chunks, a.model, model, a.cache, a.size, overlap, a.unit)
    cpath = Path(a.chunks_dir) / chunk_filename(a.size, overlap, a.unit)
    cpath.parent.mkdir(parents=True, exist_ok=True)
    cpath.write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{stats(chunks)}\nvecteurs : {vecs.shape} (cache dans {a.cache}/)\npassages : {cpath}")


def cmd_search(a):
    overlap = a.overlap if a.overlap is not None else int(a.size * 0.2)
    chunks = chunk_corpus(load_docs(a.processed), a.size, overlap, a.unit)
    model = load_model(a.model)
    vecs, info = embed_chunks(chunks, a.model, model, a.cache, a.size, overlap, a.unit)
    q = np.asarray(model.encode([prefixes(a.model)[0] + a.question],
                                normalize_embeddings=True), dtype=np.float32)[0]
    sims = vecs @ q
    for rank, j in enumerate(np.argsort(-sims)[:a.k], 1):
        c = chunks[j]
        print(f"\n#{rank}  score {sims[j]:.3f} | {c['source_file']} | page {c['page']}")
        print(c["text"][:400])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--processed", default="data/processed", type=Path)
    ap.add_argument("--cache", default="data/embeddings", type=Path)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("compare", help="compare tailles de passages et modèles")
    c.add_argument("--sizes", nargs="+", type=int, default=None)
    c.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    c.add_argument("--overlap-ratio", type=float, default=0.2)
    c.add_argument("--questions", default="data/validation_questions.json", type=Path)
    c.set_defaults(fn=cmd_compare)

    b = sub.add_parser("build", help="découpe, vectorise et sauvegarde")
    b.add_argument("--model", default=DEFAULT_MODELS[0])
    b.add_argument("--size", type=int, default=None)
    b.add_argument("--overlap", type=int, default=None)
    b.add_argument("--chunks-dir", default="data/chunks", type=Path)
    b.set_defaults(fn=cmd_build)

    s = sub.add_parser("search", help="recherche test (sans LLM)")
    s.add_argument("question")
    s.add_argument("--model", default=DEFAULT_MODELS[0])
    s.add_argument("--size", type=int, default=None)
    s.add_argument("--overlap", type=int, default=None)
    s.add_argument("-k", type=int, default=5)
    s.set_defaults(fn=cmd_search)

    for parser in (c, b, s):
        parser.add_argument("--unit", choices=["chars", "words"], default="chars")
    a = ap.parse_args()
    if a.cmd == "compare":
        if a.sizes is None:
            a.sizes = [50, 100, 150] if a.unit == "words" else [300, 500, 1000]
    elif a.size is None:
        a.size = 100 if a.unit == "words" else 500
    a.fn(a)


if __name__ == "__main__":
    main()
