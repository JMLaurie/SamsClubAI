"""
Phase 4 – RAG Pipeline
Wires together the FAISS retriever + Ollama LLM for context-aware Q&A.
Falls back to rule-based answers when Ollama is offline.
"""
from __future__ import annotations
import time
from typing import Optional

from src.phase3.llm_config import check_ollama_connection, ollama_generate
from src.phase3.prompt_library import (
    CONVERSATIONAL_PROMPT,
    ROOT_CAUSE_PROMPT,
    ACTION_RECOMMENDATION_PROMPT,
    get_playbook_recommendation,
)
from src.phase4.vector_store import similarity_search


class RAGPipeline:
    """Retrieval-Augmented Generation pipeline for anomaly Q&A."""

    def __init__(self, vector_db, model: str = None):
        self.db = vector_db
        self.model = model
        self.chat_history: list[tuple[str, str]] = []

    def _retrieve(self, query: str, k: int = 4) -> tuple[str, list[dict]]:
        results = similarity_search(query, self.db, k=k)
        context = "\n---\n".join(r["content"] for r in results)
        return context, results

    def _llm_available(self) -> bool:
        return check_ollama_connection()

    def answer(self, question: str) -> dict:
        """Main entry: retrieve context, call LLM (or fallback), return result."""
        start = time.time()
        context, sources = self._retrieve(question)
        history_str = "\n".join(
            f"User: {q}\nAssistant: {a}" for q, a in self.chat_history[-4:]
        )

        if self._llm_available():
            prompt = CONVERSATIONAL_PROMPT.format(
                context=context,
                chat_history=history_str,
                question=question,
            )
            answer_text = ollama_generate(prompt, model=self.model)
            if not answer_text:
                answer_text = self._rule_based_answer(question, context, sources)
        else:
            answer_text = self._rule_based_answer(question, context, sources)

        self.chat_history.append((question, answer_text))
        elapsed = round(time.time() - start, 2)

        return {
            "answer": answer_text,
            "sources": sources,
            "elapsed_sec": elapsed,
            "llm_used": self._llm_available(),
        }

    def explain_anomaly(self, alert: dict) -> str:
        """Generate root-cause explanation for a specific alert."""
        query = f"{alert['item']} {alert['date']} {alert['classification']} anomaly"
        context, _ = self._retrieve(query, k=3)
        pattern = (
            f"{alert['variance_pct']:+.1f}% vs forecast, "
            f"Prophet: {alert['prophet_class']}, XGBoost: {alert['xgboost_class']}"
        )
        if self._llm_available():
            prompt = ROOT_CAUSE_PROMPT.format(
                retrieved_context=context,
                item_desc=alert["item"],
                date=alert["date"],
                classification=alert["classification"],
                variance_pct=alert["variance_pct"],
                is_holiday="Yes" if alert.get("is_holiday") else "No",
                prophet_class=alert.get("prophet_class", "?"),
                xgboost_class=alert.get("xgboost_class", "?"),
                pattern=pattern,
            )
            result = ollama_generate(prompt, model=self.model)
            if result:
                return result
        return self._rule_based_explanation(alert)

    def recommend_action(self, alert: dict) -> str:
        """Generate a playbook-based action recommendation."""
        pb = get_playbook_recommendation(alert["classification"])
        if self._llm_available():
            prompt = ACTION_RECOMMENDATION_PROMPT.format(
                item_desc=alert["item"],
                store_nbr=alert["store"],
                classification=alert["classification"],
                forecasted_units=alert["forecast_units"],
                actual_units=alert["actual_units"],
                sales_impact=alert["sales_impact"],
                selected_model=alert.get("selected_model", "Original"),
                within_bounds="Yes" if alert.get("within_bounds") else "No",
            )
            result = ollama_generate(prompt, model=self.model)
            if result:
                return result
        return (
            f"1. IMMEDIATE ACTION: {pb['action']}\n"
            f"2. SHORT-TERM FIX: {pb['detail']}\n"
            f"3. MODEL ADJUSTMENT: {pb['model_tip']}"
        )

    def _rule_based_answer(self, question: str, context: str, sources: list[dict]) -> str:
        """Template-based fallback when Ollama is unavailable."""
        q_lower = question.lower()
        if not sources:
            return "No relevant anomaly records found for your query."

        top = sources[0]["metadata"] if sources[0].get("metadata") else {}
        item = top.get("item", "the item")
        date = top.get("date", "that date")
        cls = top.get("classification", "unknown")
        pct = top.get("variance_pct", 0)

        if any(w in q_lower for w in ["why", "cause", "reason", "explain"]):
            pb = get_playbook_recommendation(cls)
            return (
                f"On {date}, {item} showed a {cls} forecast pattern "
                f"({pct:+.1f}% variance). "
                f"This is likely due to demand-side variability not captured by the model. "
                f"Recommended action: {pb['action']}. {pb['detail']}"
            )
        if any(w in q_lower for w in ["recommend", "action", "what should", "fix"]):
            pb = get_playbook_recommendation(cls)
            return f"For {item} ({cls}): {pb['action']}. {pb['detail']}"
        if any(w in q_lower for w in ["summar", "overview", "how many"]):
            items_seen = list({s["metadata"].get("item", "?") for s in sources})
            return (
                f"Found {len(sources)} relevant records. "
                f"Items: {', '.join(items_seen[:5])}. "
                f"Most recent: {item} on {date} ({cls}, {pct:+.1f}% variance)."
            )
        return (
            f"Most relevant result: {item} on {date}. "
            f"Classification: {cls} ({pct:+.1f}% variance vs forecast). "
            f"Enable Ollama for detailed AI-powered explanations."
        )

    def _rule_based_explanation(self, alert: dict) -> str:
        pb = get_playbook_recommendation(alert["classification"])
        holiday_note = " This coincides with a holiday." if alert.get("is_holiday") else ""
        return (
            f"On {alert['date']}, {alert['item']} at store {alert['store']} was "
            f"{alert['classification']}-forecasted by {alert['variance_pct']:+.1f}% "
            f"({alert['actual_units']} actual vs {alert['forecast_units']} forecast).{holiday_note} "
            f"This pattern suggests the model missed a demand signal. "
            f"Recommendation: {pb['action']}. {pb['detail']}"
        )

    def clear_history(self):
        self.chat_history = []
