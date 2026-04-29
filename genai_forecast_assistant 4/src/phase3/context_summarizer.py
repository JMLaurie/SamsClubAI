"""
Phase 3 – Context Summarizer
Converts raw CSV rows into natural-language summaries for embedding + display.
"""
import pandas as pd
from typing import Optional


def row_to_text(row: pd.Series) -> str:
    """Convert a single DataFrame row into a searchable natural-language document."""
    date = str(row.get("wanted_date", ""))[:10]
    item = row.get("item_desc", "Unknown Item")
    store = row.get("store_nbr", "?")
    actual = int(row.get("sum_scan_cnt", 0))
    sales = float(row.get("sales", 0))
    fcst = int(row.get("new_forecast", row.get("fcst_unstandardized", 0)))
    prophet = int(row.get("prophet_fcst", 0))
    xgb = int(row.get("xgboost_fcst", 0))
    variance = actual - fcst
    variance_pct = (variance / fcst * 100) if fcst != 0 else 0
    classification = _consensus_class(row)
    holiday = "Yes" if int(row.get("is_holiday", 0)) else "No"
    within = "Yes" if int(row.get("within_bounds", 1)) else "No"
    sales_lost = float(row.get("original_fcst_sales_lost", 0))
    model = row.get("selected_model", "Original")
    target = int(row.get("target", 0))
    predicted = int(row.get("predicted", 0))

    return (
        f"On {date}, item '{item}' at store {store} had {actual} units sold "
        f"(sales: ${sales:.2f}). "
        f"Best forecast: {fcst} units (model: {model}). "
        f"Prophet forecast: {prophet}, XGBoost forecast: {xgb}. "
        f"Variance: {variance:+d} units ({variance_pct:+.1f}%). "
        f"Classification: {classification}. "
        f"Holiday: {holiday}. Within bounds: {within}. "
        f"Sales impact: ${sales_lost:.2f}. "
        f"Anomaly detected: {'Yes' if target else 'No'}. "
        f"Anomaly predicted: {'Yes' if predicted else 'No'}."
    )


def _consensus_class(row: pd.Series) -> str:
    """Derive a consensus anomaly classification from the three model columns."""
    classes = [
        str(row.get("unstd_class", "good")).lower(),
        str(row.get("prophet_class", "good")).lower(),
        str(row.get("xgboost_class", "good")).lower(),
    ]
    priority = ["under", "over", "insufficient", "good"]
    for p in priority:
        if classes.count(p) >= 2:
            return p
    return classes[0]


def summarize_dataframe(df: pd.DataFrame) -> list[str]:
    """Return a list of text summaries, one per row."""
    return [row_to_text(row) for _, row in df.iterrows()]


def build_anomaly_alert(row: pd.Series) -> dict:
    """Build a structured alert dict from a single anomalous row."""
    date = str(row.get("wanted_date", ""))[:10]
    item = row.get("item_desc", "Unknown")
    store = row.get("store_nbr", "?")
    actual = int(row.get("sum_scan_cnt", 0))
    fcst = int(row.get("new_forecast", row.get("fcst_unstandardized", 0)))
    variance = actual - fcst
    variance_pct = (variance / fcst * 100) if fcst != 0 else 0.0
    classification = _consensus_class(row)
    sales_impact = float(row.get("original_fcst_sales_lost", 0))
    severity = _compute_severity(abs(variance_pct), classification)

    return {
        "date": date,
        "item": item,
        "store": store,
        "actual_units": actual,
        "forecast_units": fcst,
        "variance": variance,
        "variance_pct": round(variance_pct, 1),
        "classification": classification,
        "sales_impact": round(sales_impact, 2),
        "severity": severity,
        "is_holiday": bool(int(row.get("is_holiday", 0))),
        "selected_model": row.get("selected_model", "Original"),
        "within_bounds": bool(int(row.get("within_bounds", 1))),
        "prophet_class": row.get("prophet_class", "good"),
        "xgboost_class": row.get("xgboost_class", "good"),
    }


def _compute_severity(abs_pct: float, classification: str) -> str:
    if classification == "good":
        return "Low"
    if abs_pct >= 100 or classification == "insufficient":
        return "Critical"
    if abs_pct >= 50:
        return "High"
    if abs_pct >= 20:
        return "Medium"
    return "Low"


def build_all_alerts(df: pd.DataFrame) -> list[dict]:
    """Build alert dicts for all rows (used for the anomaly dashboard)."""
    return [build_anomaly_alert(row) for _, row in df.iterrows()]
