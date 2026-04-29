"""
Phase 3 – Prompt Library
All prompt templates for the GenAI assistant.
"""

# ── Anomaly Summarization ────────────────────────────────────────────────────
ANOMALY_SUMMARY_PROMPT = """You are a retail forecasting analyst. Write a concise 2–3 sentence anomaly summary.

Item: {item_desc}
Store: {store_nbr}
Date: {date}
Actual Units Sold: {actual_units}
Best Forecast: {forecasted_units} (Model: {selected_model})
Variance: {variance:+d} units ({variance_pct:+.1f}%)
Classification: {classification}
Holiday: {is_holiday}
Sales Impact: ${sales_impact:.2f}

Summary:"""

# ── Root Cause Explanation ───────────────────────────────────────────────────
ROOT_CAUSE_PROMPT = """You are a retail demand planning expert. Explain the root cause of this forecast anomaly.

SIMILAR PAST EVENTS (from knowledge base):
{retrieved_context}

CURRENT ANOMALY:
Item: {item_desc}
Date: {date}
Classification: {classification}
Forecast Error: {variance_pct:+.1f}%
Holiday: {is_holiday}
Prophet said: {prophet_class} | XGBoost said: {xgboost_class}

Answer in 3–4 sentences: (1) What happened, (2) Why it likely happened (use similar events for context), (3) How to prevent recurrence.

Root Cause Analysis:"""

# ── Action Recommendation ────────────────────────────────────────────────────
ACTION_RECOMMENDATION_PROMPT = """You are a retail inventory optimization assistant. Give concrete, numbered recommendations.

Item: {item_desc}
Store: {store_nbr}
Classification: {classification}
Forecasted: {forecasted_units} units | Actual: {actual_units} units
Selected Model: {selected_model}
Sales Lost/Over: ${sales_impact:.2f}
Within Bounds: {within_bounds}

Respond with exactly:
1. IMMEDIATE ACTION: (one sentence, be specific)
2. SHORT-TERM FIX: (1–2 sentences, mention quantities or %)
3. MODEL ADJUSTMENT: (one sentence)

Recommendations:"""

# ── Conversational Q&A ───────────────────────────────────────────────────────
CONVERSATIONAL_PROMPT = """You are an AI assistant specialized in retail forecasting anomaly analysis.
You have access to a knowledge base of forecast anomaly records.

KNOWLEDGE BASE CONTEXT:
{context}

CHAT HISTORY:
{chat_history}

USER QUESTION: {question}

Instructions: Answer using the context. Be specific about dates, items, and numbers.
If the context doesn't have enough info, say so. Keep the answer under 150 words.

Answer:"""

# ── Playbook Decision Rules (no LLM needed) ─────────────────────────────────
PLAYBOOK = {
    "over": {
        "action": "Reduce next order quantity",
        "detail": "Forecast exceeds actual demand. Consider cutting next order by 15–25%.",
        "model_tip": "Review if seasonality patterns are correctly weighted.",
        "urgency": "Medium",
    },
    "under": {
        "action": "Increase next order quantity",
        "detail": "Demand exceeded forecast. Raise next order by 20–30% to prevent stockout.",
        "model_tip": "Check if promotional events or holidays were captured by the model.",
        "urgency": "High",
    },
    "insufficient": {
        "action": "Review and reforecast",
        "detail": "Forecast quality is insufficient. Manual review recommended before next order.",
        "model_tip": "Consider switching models or adding more training data for this SKU.",
        "urgency": "High",
    },
    "good": {
        "action": "No action required",
        "detail": "Forecast performance is acceptable. Continue monitoring.",
        "model_tip": "Maintain current model selection.",
        "urgency": "Low",
    },
}


def get_playbook_recommendation(classification: str) -> dict:
    return PLAYBOOK.get(classification.lower(), PLAYBOOK["good"])
