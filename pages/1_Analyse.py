"""Étape 7 : page analytique Streamlit, affichée à côté du chat"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import (
    ROOT, corpus_summary, format_counts, load_chunks, load_processed,
    chunk_word_lengths, top_keywords,
)

st.set_page_config(page_title="Analyse · NeuroLex RAG", page_icon="📊", layout="wide")
st.title("📊 Analyse du corpus")
st.caption("Étape 7 — Analyse exploratoire des documents et des passages indexés")

@st.cache_data(show_spinner=False)
def get_stats():
    documents = load_processed()
    passages = load_chunks()
    return documents, passages

docs, chunks = get_stats()
if not docs:
    st.error("Aucun document traité trouvé dans data/processed/. Lance : python -m src.pipeline")
    st.stop()
if not chunks:
    st.warning("Aucun fichier de chunks trouvé dans data/chunks/. Lance : python -m src.chunking --unit words --size 150 --overlap 30")

stats = corpus_summary(docs, chunks)
a, b, c, d = st.columns(4)
a.metric("Documents", stats["n_documents"])
b.metric("Passages", stats["n_chunks"])
c.metric("Formats", stats["n_formats"])
d.metric("Mots / passage (moy.)", stats["mean_words_per_chunk"])

st.divider()
col1, col2 = st.columns(2)
with col1:
    st.subheader("1. Documents par format")
    counts = format_counts(docs)
    df_fmt = pd.DataFrame([{"format": name.upper(), "documents": n} for name, n in counts.items()])
    fig_fmt = px.pie(df_fmt, names="format", values="documents", hole=0.48)
    fig_fmt.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_fmt, use_container_width=True)
    st.caption("Permet de vérifier la diversité des formats du corpus.")

with col2:
    st.subheader("2. Mots-clés les plus fréquents")
    top = st.slider("Nombre de mots affichés", min_value=5, max_value=25, value=12)
    keywords = top_keywords(docs, top)
    if keywords:
        df_kw = pd.DataFrame(keywords, columns=["mot", "occurrences"])
        fig_kw = px.bar(df_kw.iloc[::-1], x="occurrences", y="mot", orientation="h")
        fig_kw.update_layout(yaxis_title="", xaxis_title="Occurrences")
        st.plotly_chart(fig_kw, use_container_width=True)
    else:
        st.info("Pas de mots-clés disponibles.")
    st.caption("Fréquences après retrait des mots vides les plus courants. Analyse exploratoire, pas classification automatique.")

st.subheader("3. Distribution des tailles des passages")
if chunks:
    lengths = chunk_word_lengths(chunks)
    df_len = pd.DataFrame({"mots": lengths})
    fig_len = px.histogram(df_len, x="mots", nbins=25, labels={"mots": "Nombre de mots par chunk"})
    fig_len.update_layout(yaxis_title="Nombre de passages")
    st.plotly_chart(fig_len, use_container_width=True)
    st.caption("La taille cible est de 150 mots, avec 30 mots de chevauchement. Certains passages de fin de document sont plus courts.")
else:
    st.info("Le graphique apparaîtra dès que les chunks auront été générés.")

with st.expander("🔎 À propos des données et limites"):
    st.write("Les documents sont lus depuis data/processed et les chunks depuis data/chunks. Les calculs sont locaux.")
    st.write("Un mot fréquent n'est pas nécessairement un mot-clé important ; il peut rester des termes génériques malgré le filtrage.")
    st.write("Les tailles sont mesurées en mots, car c'est l'unité utilisée dans notre configuration finale.")
    st.write("Pour rafraîchir après une réindexation : menu de Streamlit → Clear cache, puis recharge la page.")
