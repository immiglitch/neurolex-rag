"""Étapes 4-5 : API REST locale NeuroLex

Lancer : python -m uvicorn src.api:app --reload
Tester : http://127.0.0.1:8000/docs
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .vector_store import index_corpus, search_passages, collection_existing
from .rag import answer_question

app = FastAPI(title="NeuroLex RAG", version="0.5.0", description="RAG local sur la santé mentale et le sport")


class SearchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    k: int = Field(default=5, ge=1, le=10)


class IndexRequest(BaseModel):
    reparse: bool = False


@app.get("/health")
def health():
    try:
        n = collection_existing().count()
    except Exception:
        n = 0
    return {"status": "ok", "indexed_chunks": n}


@app.post("/index")
def index(body: IndexRequest):
    try:
        return index_corpus(reparse=body.reparse)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/search")
def search(body: SearchRequest):
    try:
        return {"question": body.question, "results": search_passages(body.question, body.k)}
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/chat")
def chat(body: SearchRequest):
    try:
        return answer_question(body.question, body.k)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
