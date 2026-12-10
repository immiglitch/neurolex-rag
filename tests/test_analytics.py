from src.analytics import chunk_word_lengths, corpus_summary, format_counts, normalize_word, top_keywords


def test_counts():
    docs = [
        {"format": "pdf", "pages": [{"text": "Le sport aide la sante mentale. Sport et bien-etre."}]},
        {"format": "html", "pages": [{"text": "Activite physique et sante mentale."}]},
    ]
    assert format_counts(docs) == {"html": 1, "pdf": 1}
    assert corpus_summary(docs, [{"text": "trois petits mots"}])["n_chunks"] == 1
    assert chunk_word_lengths([{"text": "un deux trois"}]) == [3]
    assert normalize_word("Santé") == "sante"
    assert any(w == "sport" and n == 2 for w, n in top_keywords(docs))
