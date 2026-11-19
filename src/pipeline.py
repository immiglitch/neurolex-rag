"""Étape 2 : parsing + nettoyage du corpus -> JSON unifié.

Usage :  python -m src.pipeline --raw data/raw --out data/processed
"""
import argparse
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

from .cleaning import clean_text, has_mojibake, strip_repeated_lines
from .parsers import PARSERS

MIN_CHARS_WARN = 500
# Dossiers créés par « Enregistrer la page sous » (images, scripts, pubs…) : ignorés
RESOURCE_DIR_SUFFIXES = ("_files", "_fichiers")


def is_resource(path: Path, raw_dir: Path) -> bool:
    rel = path.relative_to(raw_dir)
    return any(part.lower().endswith(RESOURCE_DIR_SUFFIXES) for part in rel.parts[:-1])


def slugify(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower() or "doc"


def process_file(path: Path) -> dict:
    fmt, parser = PARSERS[path.suffix.lower()]
    parsed = parser(path)
    raw_pages = parsed["pages"]
    raw_texts = [p["text"] for p in raw_pages]
    raw_chars = sum(len(t) for t in raw_texts)

    removed = []
    texts = raw_texts
    if fmt == "pdf":
        texts, removed = strip_repeated_lines(texts)
    merge = fmt in ("pdf", "txt")
    cleaned = [clean_text(t, merge_lines=merge) for t in texts]

    # on garde la numérotation d'origine ; les pages vides sont écartées
    pages = [{"page": p["page"], "text": t} for p, t in zip(raw_pages, cleaned) if t]
    n_chars = sum(len(p["text"]) for p in pages)

    warnings = []
    if n_chars == 0:
        warnings.append("aucun texte extrait (PDF scanné ?)")
    elif n_chars < MIN_CHARS_WARN:
        warnings.append(f"texte très court ({n_chars} caractères)")
    empty = len(raw_pages) - len(pages)
    if fmt == "pdf" and empty:
        warnings.append(f"{empty} page(s) vide(s) sur {len(raw_pages)}")
    if any(has_mojibake(p["text"]) for p in pages):
        warnings.append("encodage suspect (caractères type « Ã© » restants)")

    first_raw = next((t for t in raw_texts if t.strip()), "")
    first_clean = pages[0]["text"] if pages else ""
    return {
        "doc": {
            "doc_id": slugify(path.stem) + "__" + fmt,
            "source_file": path.name,
            "format": fmt,
            "title": parsed["title"],
            "date": datetime.fromtimestamp(path.stat().st_mtime).date().isoformat(),
            "processed_at": datetime.now().isoformat(timespec="seconds"),
            "n_pages_source": len(raw_pages),
            "n_chars": n_chars,
            "meta": parsed["meta"],
            "warnings": warnings,
            "pages": pages,
        },
        "stats": {
            "raw_chars": raw_chars,
            "removed_lines": removed,
            "sample_before": first_raw[:300],
            "sample_after": first_clean[:300],
        },
    }


def process_corpus(raw_dir: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.json"):  # évite les JSON périmés d'un lancement précédent
        old.unlink()
    report, ignored, n_resources = [], Counter(), 0
    for path in sorted(raw_dir.rglob("*")):
        if not path.is_file() or path.name.startswith("."):
            continue
        if is_resource(path, raw_dir):
            n_resources += 1
            continue
        ext = path.suffix.lower()
        if ext not in PARSERS:
            ignored[ext or "(sans extension)"] += 1
            continue
        entry = {"source_file": path.name, "format": PARSERS[ext][0]}
        try:
            res = process_file(path)
        except Exception as exc:  # un fichier cassé ne bloque pas le corpus
            entry.update(status="erreur", error=f"{type(exc).__name__}: {exc}")
            report.append(entry)
            continue
        doc = res["doc"]
        if doc["n_chars"] == 0:  # rien d'exploitable : pas de JSON
            entry.update(status="vide", pages=doc["n_pages_source"], warnings=doc["warnings"])
            report.append(entry)
            continue
        (out_dir / f"{doc['doc_id']}.json").write_text(
            json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        entry.update(status="ok", doc_id=doc["doc_id"], pages=doc["n_pages_source"],
                     raw_chars=res["stats"]["raw_chars"], clean_chars=doc["n_chars"],
                     removed_lines=res["stats"]["removed_lines"],
                     warnings=doc["warnings"],
                     sample_before=res["stats"]["sample_before"],
                     sample_after=res["stats"]["sample_after"])
        report.append(entry)

    summary = {"by_format": {}, "ok": 0, "empty": 0, "errors": 0,
               "ignored_by_extension": dict(ignored), "resource_files_skipped": n_resources}
    for e in report:
        if e["status"] == "ok":
            summary["ok"] += 1
            summary["by_format"][e["format"]] = summary["by_format"].get(e["format"], 0) + 1
        elif e["status"] == "vide":
            summary["empty"] += 1
        else:
            summary["errors"] += 1
    (out_dir / "_corpus_report.json").write_text(
        json.dumps({"summary": summary, "documents": report}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    return report, summary


def print_report(report, summary):
    print(f"{'fichier':55} {'fmt':5} {'pages':>5} {'brut':>8} {'nettoyé':>8}  alertes")
    for e in report:
        name = e["source_file"][:55]
        if e["status"] == "erreur":
            print(f"{name:55} {e['format']:5} ERREUR  {e['error']}")
        elif e["status"] == "vide":
            print(f"{name:55} {e['format']:5} {e['pages']:>5} {'':>8} {'':>8}  "
                  f"VIDE, aucun JSON écrit ({'; '.join(e['warnings'])})")
        else:
            warn = "; ".join(e["warnings"]) or "-"
            print(f"{name:55} {e['format']:5} {e['pages']:>5} "
                  f"{e['raw_chars']:>8} {e['clean_chars']:>8}  {warn}")
    print(f"\n{summary['ok']} document(s) écrit(s) {summary['by_format']}, "
          f"{summary['empty']} vide(s), {summary['errors']} erreur(s)")
    if summary["resource_files_skipped"]:
        print(f"{summary['resource_files_skipped']} fichier(s) de dossiers *_files / *_fichiers "
              "ignoré(s) (images, scripts, CSS des pages enregistrées)")
    if summary["ignored_by_extension"]:
        print("Autres fichiers ignorés (format non géré) :", summary["ignored_by_extension"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", default="data/raw", type=Path)
    ap.add_argument("--out", default="data/processed", type=Path)
    args = ap.parse_args()
    report, summary = process_corpus(args.raw, args.out)
    print_report(report, summary)


if __name__ == "__main__":
    main()
