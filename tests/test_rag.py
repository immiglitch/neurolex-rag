"""Tests légers des étapes 4-5 sans téléchargement de modèle ni Ollama"""
from unittest.mock import patch, Mock
from src.rag import answer_question


def test_reponse_sans_passage():
    with patch("src.rag.search_passages", return_value=[]):
        result = answer_question("Quelle est la capitale de l'Australie ?")
    assert "ne dispose pas" in result["answer"]
    assert result["sources"] == []


def test_reponse_sourcee():
    passages = [{"source_file": "test.pdf", "page": 3, "text": "Le sport peut aider à réduire le stress.", "score": 0.9}]
    mocked_response = Mock()
    mocked_response.json.return_value = {"message": {"content": "Il peut réduire le stress [S1]."}}
    mocked_response.raise_for_status.return_value = None
    with patch("src.rag.search_passages", return_value=passages), patch("src.rag.requests.post", return_value=mocked_response):
        result = answer_question("Quel est l'effet du sport sur le stress ?")
    assert "[S1]" in result["answer"]
    assert result["sources"][0]["page"] == 3
