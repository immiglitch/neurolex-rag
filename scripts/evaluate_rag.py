"""Étape 8 : rejouer les 10 questions de validation contre FastAPI

Usage : python scripts/evaluate_rag.py --questions data/validation_questions.json
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

import requests


def load_questions(path: Path) -> list[dict]:
    questions = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(questions, list):
        raise ValueError("Le fichier de questions doit contenir une liste JSON.")
    if not questions:
        raise ValueError("Aucune question à évaluer.")
    if any(not isinstance(q, dict) or not q.get("question") for q in questions):
        raise ValueError("Chaque entrée doit contenir un champ 'question'.")
    return questions


def retrieve_source_keys(results: list[dict]) -> list[str]:
    return [str(r.get("source_file", "")) for r in results]


def has_expected_source(results: list[dict], expected: str) -> bool | None:
    if not expected:
        return None
    return any(expected.casefold() in source.casefold() for source in retrieve_source_keys(results))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", default="data/validation_questions.json")
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--output", default="data/evaluation_recette.csv")
    parser.add_argument("--skip-chat", action="store_true", help="Évaluer seulement la récupération (rapide)")
    args = parser.parse_args()

    path = Path(args.questions)
    if not path.is_file():
        print(f"Fichier introuvable : {path}. Consulte docs/questions_validation_neurolex.md", file=sys.stderr)
        return 2
    questions = load_questions(path)
    if not 1 <= args.k <= 10:
        raise ValueError("K doit être compris entre 1 et 10.")
    api = args.api.rstrip("/")
    try:
        health = requests.get(f"{api}/health", timeout=10)
        health.raise_for_status()
    except requests.RequestException as exc:
        print(f"API inaccessible : {exc}", file=sys.stderr)
        return 2

    rows = []
    for index, item in enumerate(questions, 1):
        question = str(item["question"])
        expected = str(item.get("source_key") or "")
        print(f"[{index}/{len(questions)}] {question}", flush=True)
        row = {"id": item.get("id", index), "question": question, "source_attendue": expected,
               "hit_top_k": "", "sources_recherche": "", "reponse_rag": "",
               "reponse_correcte_a_verifier": "", "sources_correctes_a_verifier": "", "erreur": ""}
        try:
            body = {"question": question, "k": args.k}
            r = requests.post(f"{api}/search", json=body, timeout=120)
            r.raise_for_status()
            results = r.json().get("results", [])
            row["sources_recherche"] = " | ".join(retrieve_source_keys(results))
            hit = has_expected_source(results, expected)
            row["hit_top_k"] = "oui" if hit else ("non" if hit is False else "non renseigne")
            if not args.skip_chat:
                r = requests.post(f"{api}/chat", json=body, timeout=300)
                r.raise_for_status()
                row["reponse_rag"] = str(r.json().get("answer", ""))
        except (requests.RequestException, ValueError, KeyError) as exc:
            row["erreur"] = str(exc)
        rows.append(row)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    known = [r for r in rows if r["hit_top_k"] in {"oui", "non"}]
    found = sum(r["hit_top_k"] == "oui" for r in known)
    print(f"\nRecette sauvegardée : {output}")
    if known:
        print(f"Hit@{args.k} (vérification par nom de fichier) : {found}/{len(known)}")
    print("À vérifier MANUELLEMENT dans le CSV : exactitude de chaque réponse et des sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
