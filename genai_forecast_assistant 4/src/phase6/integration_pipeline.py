"""
Phase 6 – Integration Pipeline
Orchestrates all phases: data load → vector store → RAG pipeline.
Single entry point used by app.py.
"""
from __future__ import annotations
import sys
from pathlib import Path
from typing import Optional
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from src.phase4.data_ingestion import load_data, get_data_summary
from src.phase4.vector_store import get_or_build_store, rebuild_store
from src.phase4.rag_pipeline import RAGPipeline
from src.phase3.llm_config import check_ollama_connection, get_available_models, get_best_model
from src.phase6.performance_monitor import PerformanceMonitor


class ForecastAssistant:
    """
    Top-level orchestrator. Call ForecastAssistant.build() to initialise.
    """

    def __init__(self, df: pd.DataFrame, db, pipeline: RAGPipeline, monitor: PerformanceMonitor):
        self.df = df
        self.db = db
        self.pipeline = pipeline
        self.monitor = monitor
        self.data_summary = get_data_summary(df)

    @classmethod
    def build(cls, data_path: str | Path = None, model: str = None, force_rebuild: bool = False):
        """Load data, build/load vector store, initialise RAG pipeline."""
        df = load_data(data_path) if data_path else load_data()
        db = rebuild_store(df) if force_rebuild else get_or_build_store(df)
        chosen_model = model or get_best_model()
        pipeline = RAGPipeline(db, model=chosen_model)
        monitor = PerformanceMonitor()
        return cls(df, db, pipeline, monitor)

    def chat(self, question: str) -> dict:
        """Ask a free-form question. Returns answer + metadata."""
        result = self.pipeline.answer(question)
        self.monitor.record(
            query=question,
            answer=result["answer"],
            elapsed=result["elapsed_sec"],
            llm_used=result["llm_used"],
        )
        return result

    def explain(self, alert: dict) -> str:
        """Generate root-cause explanation for a specific alert."""
        return self.pipeline.explain_anomaly(alert)

    def recommend(self, alert: dict) -> str:
        """Generate playbook-based action recommendation for an alert."""
        return self.pipeline.recommend_action(alert)

    def system_status(self) -> dict:
        ollama_ok = check_ollama_connection()
        models = get_available_models()
        return {
            "ollama_online": ollama_ok,
            "active_model": self.pipeline.model or "None",
            "available_models": models,
            "vector_store_docs": self.db.index.ntotal if hasattr(self.db, "index") else "N/A",
            "data_summary": self.data_summary,
            "performance": self.monitor.get_stats(),
        }

    def run_health_checks(self) -> list[dict]:
        """Phase 6 functional health checks."""
        results = []

        # 1. Data load
        try:
            assert len(self.df) > 0
            results.append({"check": "Data Load", "status": "PASS", "detail": f"{len(self.df)} rows loaded"})
        except Exception as e:
            results.append({"check": "Data Load", "status": "FAIL", "detail": str(e)})

        # 2. Vector store
        try:
            hits = self.db.similarity_search("forecast anomaly", k=1)
            assert len(hits) > 0
            results.append({"check": "Vector Store", "status": "PASS", "detail": f"Retrieved {len(hits)} doc(s)"})
        except Exception as e:
            results.append({"check": "Vector Store", "status": "FAIL", "detail": str(e)})

        # 3. RAG pipeline
        try:
            r = self.chat("Show me one anomaly example")
            assert len(r["answer"]) > 10
            results.append({"check": "RAG Pipeline", "status": "PASS", "detail": f"{r['elapsed_sec']}s"})
        except Exception as e:
            results.append({"check": "RAG Pipeline", "status": "FAIL", "detail": str(e)})

        # 4. Ollama
        ollama_ok = check_ollama_connection()
        results.append({
            "check": "Ollama LLM",
            "status": "PASS" if ollama_ok else "WARN",
            "detail": "Online" if ollama_ok else "Offline – using rule-based fallback",
        })

        return results
