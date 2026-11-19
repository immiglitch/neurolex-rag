from src.cleaning import clean_text, fix_mojibake, strip_repeated_lines


def test_mojibake():
    assert fix_mojibake("santÃ© mentale") == "santé mentale"
    assert fix_mojibake("santé mentale") == "santé mentale"


def test_dehyphenation_and_merge():
    raw = "La santé men-\ntale est un état\nde bien-être."
    assert clean_text(raw, merge_lines=True) == "La santé mentale est un état de bien-être."


def test_keeps_compound_words_and_lists():
    raw = "Intro\n- un\n- deux\n\nPeut-être\nplus tard"
    out = clean_text(raw, merge_lines=True)
    assert "- un\n- deux" in out
    assert "Peut-être plus tard" in out


def test_spaces_and_ligatures():
    assert clean_text("ﬁn\u00a0du\u202f  texte") == "fin du texte"


def test_repeated_headers_and_page_numbers():
    body = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot"]
    pages = [f"Rapport OMS 2022\n{body[i]} un\n{body[i]} deux\n{body[i]} trois\n"
             f"{body[i]} quatre\n{body[i]} cinq\nPage {i + 1}" for i in range(6)]
    cleaned, removed = strip_repeated_lines(pages)
    assert "Rapport OMS" not in cleaned[2] and "Page" not in cleaned[2]
    assert "charlie un" in cleaned[2] and "charlie cinq" in cleaned[2]
    assert removed


def test_short_doc_keeps_everything():
    cleaned, removed = strip_repeated_lines(["A\nB", "A\nC"])
    assert cleaned == ["A\nB", "A\nC"] and not removed
