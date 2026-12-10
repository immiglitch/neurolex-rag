"""NeuroLex RAG — étape 6 : interface web Streamlit

Lancement depuis la racine du projet : streamlit run app.py
Pré-requis : API FastAPI disponible à http://127.0.0.1:8000
"""
from __future__ import annotations

import os
from pathlib import Path

import requests
import streamlit as st

API_URL = os.getenv("NEUROLEX_API_URL", "http://127.0.0.1:8000").rstrip("/")
ABSTENTION = "Je ne dispose pas de cette information dans les documents du corpus."

st.set_page_config(
    page_title="NeuroLex RAG",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {max-width: 920px; padding-top: 2rem;}
      h1 {letter-spacing: -.035em;}
      [data-testid="stChatMessage"] {border-radius: 16px;}
      .small-note {color: #7c8798; font-size: .88rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []


def api_health() -> tuple[bool, str]:
    try:
        resp = requests.get(f"{API_URL}/health", timeout=4)
        resp.raise_for_status()
        data = resp.json()
        return True, f"API active · {data.get('indexed_chunks', '?')} passages indexés"
    except requests.RequestException:
        return False, "API inaccessible"
    except (ValueError, TypeError):
        return False, "Réponse de l'API illisible"


def ask_api(question: str, k: int) -> dict:
    try:
        resp = requests.post(
            f"{API_URL}/chat",
            json={"question": question, "k": k},
            timeout=240,
        )
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, dict) or not isinstance(data.get("answer"), str):
            raise ValueError("Réponse inattendue : champ 'answer' absent.")
        return data
    except requests.HTTPError as exc:
        detail = ""
        try:
            detail = resp.json().get("detail", "")
        except (ValueError, AttributeError):
            pass
        raise RuntimeError(f"Erreur de l'API ({resp.status_code}) : {detail or exc}") from exc
    except requests.ConnectionError as exc:
        raise RuntimeError("Impossible de joindre FastAPI. Lance : python -m uvicorn src.api:app") from exc
    except requests.Timeout as exc:
        raise RuntimeError("La génération est trop longue. Vérifie Ollama et réessaie.") from exc
    except (ValueError, requests.RequestException) as exc:
        raise RuntimeError(f"Réponse de l'API invalide : {exc}") from exc


def render_sources(sources: list[dict], *, answer: str) -> None:
    if not sources:
        return
    # La version actuelle de /chat retourne les candidats même si le modèle s'abstient.
    # Ne pas les présenter comme des preuves d'une réponse hors corpus.
    rejected = ABSTENTION.lower() in answer.lower()
    heading = "Passages retrouvés (non pertinents pour cette question)" if rejected else "Sources et extraits"
    with st.expander(f"📚 {heading} · {len(sources)}", expanded=False):
        if rejected:
            st.info("La recherche vectorielle renvoie toujours des candidats. Le modèle a refusé de répondre à partir de ces extraits.")
        for source in sources:
            if not isinstance(source, dict):
                continue
            ref = str(source.get("reference") or "?")
            filename = Path(str(source.get("source_file") or "Document inconnu")).name
            page = source.get("page")
            score = source.get("score")
            meta = f"[{ref}] **{filename}**"
            if page is not None and page != -1:
                meta += f" · page {page}"
            if isinstance(score, (int, float)):
                meta += f" · similarité {score:.3f}"
            st.markdown(meta)
            st.caption(str(source.get("excerpt") or "Aucun extrait disponible."))
            st.divider()


with st.sidebar:
    st.title("⚙️ Paramètres")
    k = st.slider("Nombre de passages (K)", min_value=1, max_value=10, value=5)
    st.caption("K correspond au nombre de passages envoyés au modèle de génération.")
    ok, status = api_health()
    if ok:
        st.success(status)
    else:
        st.error(status)
        st.caption("Dans un autre terminal : python -m uvicorn src.api:app")
    if st.button("🗑️ Effacer la conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.caption("NeuroLex · Corpus : santé mentale et sport")
    st.caption("Recherche : E5-small + ChromaDB")
    st.caption("Génération : Qwen 2.5 via Ollama")

st.title("🧠 NeuroLex RAG")
st.write("Pose une question sur la **santé mentale et le sport**. NeuroLex recherche des passages dans le corpus puis génère une réponse avec ses sources.")

if not st.session_state.messages:
    st.info("Exemple : « Quels sont les bienfaits du sport sur la santé mentale ? »")

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item["role"] == "assistant":
            render_sources(item.get("sources", []), answer=item["content"])

question = st.chat_input("Écris ta question sur le sport et la santé mentale…")
if question:
    question = question.strip()
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Recherche dans le corpus et génération de la réponse…"):
                try:
                    response = ask_api(question, k)
                except RuntimeError as exc:
                    st.error(str(exc))
                else:
                    answer = response["answer"]
                    sources = response.get("sources") or []
                    st.markdown(answer)
                    render_sources(sources, answer=answer)
                    st.session_state.messages.append({
                        "role": "assistant", "content": answer, "sources": sources
                    })
