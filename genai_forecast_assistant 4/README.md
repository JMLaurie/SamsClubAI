# 🛒 GenAI Forecast Anomaly Assistant
> Phases 3–6 of the Retail Forecast Monitoring Pipeline

## Architecture

```
KPI_outcome.csv
      │
      ▼
Phase 4: Data Ingestion + FAISS Vector Store
      │             (sentence-transformers embeddings)
      ▼
Phase 3: LangChain + Ollama LLM (llama3.2 / mistral)
      │   Prompt Library  ·  Context Summarizer
      ▼
Phase 4: RAG Pipeline (retrieve → generate)
      │
      ▼
Phase 5: Streamlit UI  ──►  Dashboard · Chat · Explorer
      │
      ▼
Phase 6: Integration · Health Checks · Performance Monitor
```

## Quick Start

### 1. Place your data
```
data/KPI_outcome.csv
```

### 2. One-time setup
```bash
chmod +x setup.sh && ./setup.sh
```

Or manually:
```bash
pip install -r requirements.txt

# Install Ollama (free local LLM)
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.2        # ~2GB download, one time
```

### 3. Run
```bash
# Terminal 1 – start Ollama
ollama serve

# Terminal 2 – launch app
streamlit run app.py
```

Open **http://localhost:8501**

---

## LLM Models (all free via Ollama)
| Model | Size | RAM needed | Best for |
|-------|------|------------|---------|
| `llama3.2:3b` | 2 GB | 4 GB | Fast, good quality |
| `mistral:7b` | 4 GB | 8 GB | Better reasoning |
| `gemma2:2b` | 1.5 GB | 3 GB | Lowest resource use |

Pull any model with `ollama pull <name>`. The app auto-detects what's available.

> **No Ollama?** The app still works in **rule-based fallback mode** using playbook
> logic + retrieved context. Zero API keys needed.

---

## Project Structure
```
genai_forecast_assistant/
├── app.py                          ← Streamlit entry point (Phase 5)
├── requirements.txt
├── setup.sh
├── data/
│   └── KPI_outcome.csv             ← Place your data here
├── src/
│   ├── phase3/
│   │   ├── llm_config.py           ← Ollama LLM initialisation
│   │   ├── prompt_library.py       ← All prompt templates + playbook rules
│   │   └── context_summarizer.py  ← Row → text conversion for embedding
│   ├── phase4/
│   │   ├── data_ingestion.py       ← CSV load + feature engineering
│   │   ├── vector_store.py         ← FAISS build/load/search
│   │   └── rag_pipeline.py         ← RAG Q&A + explanation + recommendation
│   ├── phase5/
│   │   └── (UI logic in app.py)
│   └── phase6/
│       ├── integration_pipeline.py ← ForecastAssistant orchestrator
│       └── performance_monitor.py  ← Latency tracking + logging
└── outputs/
    ├── logs/                       ← Query logs (JSONL)
    └── vector_store/               ← FAISS index (auto-generated)
```

---

## App Tabs
| Tab | What it does |
|-----|-------------|
| 📊 **Dashboard** | KPI cards, anomaly timeline, classification mix, out-of-bounds alert table |
| 🤖 **AI Chat** | RAG-powered conversational Q&A with source citations |
| 🔍 **Explorer** | Filter anomalies by severity; click Explain / Recommend per row |
| ⚙️ **System** | Health checks, latency metrics, query log, vector store info |

---

## Prompt Library Highlights
- `ANOMALY_SUMMARY_PROMPT` — 2-3 sentence plain-English anomaly summary
- `ROOT_CAUSE_PROMPT` — root-cause analysis using retrieved similar events
- `ACTION_RECOMMENDATION_PROMPT` — numbered playbook recommendations
- `CONVERSATIONAL_PROMPT` — multi-turn chat with history + RAG context

## Playbook Rules (no LLM needed)
| Classification | Immediate Action |
|----------------|-----------------|
| `under` | Increase next order 20–30% |
| `over` | Reduce next order 15–25% |
| `insufficient` | Manual review + model switch |
| `good` | No action required |
