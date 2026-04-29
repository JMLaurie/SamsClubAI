"""
Phase 4 – FAISS Vector Store
Builds and persists a FAISS index from anomaly text summaries.
Embeddings: sentence-transformers/all-MiniLM-L6-v2 (free, local, ~80 MB).
"""
import os
import pickle
from pathlib import Path
from typing import Optional
import pandas as pd

STORE_PATH = Path(__file__).resolve().parents[3] / "outputs" / "vector_store"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def _get_embeddings():
    from langchain_huggingface import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(
        model_name=EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def build_vector_store(texts: list[str], metadatas: list[dict] | None = None):
    """Build FAISS index from text list. Saves to disk and returns retriever."""
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document

    embeddings = _get_embeddings()
    docs = [
        Document(page_content=t, metadata=metadatas[i] if metadatas else {"idx": i})
        for i, t in enumerate(texts)
    ]
    db = FAISS.from_documents(docs, embeddings)
    STORE_PATH.mkdir(parents=True, exist_ok=True)
    db.save_local(str(STORE_PATH))
    print(f"[VectorStore] Built index with {len(docs)} documents → {STORE_PATH}")
    return db


def load_vector_store():
    """Load existing FAISS index from disk. Returns None if not found."""
    if not (STORE_PATH / "index.faiss").exists():
        return None
    from langchain_community.vectorstores import FAISS
    embeddings = _get_embeddings()
    db = FAISS.load_local(str(STORE_PATH), embeddings, allow_dangerous_deserialization=True)
    print(f"[VectorStore] Loaded index from {STORE_PATH}")
    return db


def get_or_build_store(df: pd.DataFrame):
    """Load existing store or build a fresh one from df."""
    store = load_vector_store()
    if store:
        return store
    from src.phase3.context_summarizer import summarize_dataframe, build_all_alerts
    texts = summarize_dataframe(df)
    alerts = build_all_alerts(df)
    return build_vector_store(texts, metadatas=alerts)


def similarity_search(query: str, db, k: int = 5) -> list[dict]:
    """Return top-k documents most similar to query."""
    results = db.similarity_search_with_score(query, k=k)
    return [
        {"content": doc.page_content, "metadata": doc.metadata, "score": float(score)}
        for doc, score in results
    ]


def rebuild_store(df: pd.DataFrame):
    """Force-rebuild the vector store (e.g., after new data)."""
    import shutil
    if STORE_PATH.exists():
        shutil.rmtree(STORE_PATH)
    return get_or_build_store(df)
