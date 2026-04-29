"""
Phase 4 – Data Ingestion
Loads and preprocesses KPI_outcome.csv for use across the pipeline.
"""
import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[3] / "data" / "KPI_outcome.csv"


def load_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["wanted_date"] = pd.to_datetime(df["wanted_date"], utc=True).dt.tz_localize(None)
    df = df.sort_values("wanted_date").reset_index(drop=True)

    # Derived columns
    df["consensus_class"] = df.apply(_consensus, axis=1)
    df["variance_units"] = df["sum_scan_cnt"] - df["new_forecast"]
    df["variance_pct"] = df.apply(
        lambda r: (r["variance_units"] / r["new_forecast"] * 100)
        if r["new_forecast"] != 0 else 0.0,
        axis=1,
    )
    df["severity"] = df.apply(
        lambda r: _severity(abs(r["variance_pct"]), r["consensus_class"]), axis=1
    )
    df["date_str"] = df["wanted_date"].dt.strftime("%Y-%m-%d")
    return df


def _consensus(row: pd.Series) -> str:
    classes = [
        str(row.get("unstd_class", "good")).lower(),
        str(row.get("prophet_class", "good")).lower(),
        str(row.get("xgboost_class", "good")).lower(),
    ]
    for p in ["under", "over", "insufficient", "good"]:
        if classes.count(p) >= 2:
            return p
    return classes[0]


def _severity(abs_pct: float, classification: str) -> str:
    if classification == "good":
        return "Low"
    if abs_pct >= 100 or classification == "insufficient":
        return "Critical"
    if abs_pct >= 50:
        return "High"
    if abs_pct >= 20:
        return "Medium"
    return "Low"


def get_data_summary(df: pd.DataFrame) -> dict:
    return {
        "total_rows": len(df),
        "items": sorted(df["item_desc"].unique().tolist()),
        "stores": sorted(df["store_nbr"].unique().tolist()),
        "date_range": (df["wanted_date"].min(), df["wanted_date"].max()),
        "anomaly_rows": int((df["within_bounds"] == 0).sum()),
        "total_sales_impact": float(df["original_fcst_sales_lost"].sum()),
        "class_counts": df["consensus_class"].value_counts().to_dict(),
    }
