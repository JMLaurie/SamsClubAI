"""
Phase 6 – Performance Monitor
Tracks response latency, logs queries/responses, and reports system health.
"""
import json
import time
import logging
from pathlib import Path
from datetime import datetime
from collections import deque

LOG_DIR = Path(__file__).resolve().parents[3] / "outputs" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_DIR / "assistant.log"),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

_query_log: deque = deque(maxlen=500)


class PerformanceMonitor:
    def __init__(self):
        self.session_start = datetime.now()
        self.query_count = 0
        self.error_count = 0
        self.total_latency = 0.0
        self.latencies: list[float] = []

    def record(self, query: str, answer: str, elapsed: float, llm_used: bool, error: bool = False):
        self.query_count += 1
        self.total_latency += elapsed
        self.latencies.append(elapsed)
        if error:
            self.error_count += 1

        entry = {
            "ts": datetime.now().isoformat(),
            "query": query[:200],
            "answer_len": len(answer),
            "elapsed_sec": elapsed,
            "llm_used": llm_used,
            "error": error,
        }
        _query_log.append(entry)
        logging.info(json.dumps(entry))

    def get_stats(self) -> dict:
        avg_lat = self.total_latency / max(self.query_count, 1)
        p95 = sorted(self.latencies)[int(len(self.latencies) * 0.95)] if self.latencies else 0
        return {
            "session_start": self.session_start.isoformat(),
            "total_queries": self.query_count,
            "error_count": self.error_count,
            "error_rate_pct": round(self.error_count / max(self.query_count, 1) * 100, 1),
            "avg_latency_sec": round(avg_lat, 2),
            "p95_latency_sec": round(p95, 2),
            "min_latency_sec": round(min(self.latencies, default=0), 2),
            "max_latency_sec": round(max(self.latencies, default=0), 2),
        }

    def get_recent_queries(self, n: int = 20) -> list[dict]:
        return list(_query_log)[-n:]

    def export_log(self) -> Path:
        out = LOG_DIR / f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        with open(out, "w") as f:
            for entry in _query_log:
                f.write(json.dumps(entry) + "\n")
        return out
