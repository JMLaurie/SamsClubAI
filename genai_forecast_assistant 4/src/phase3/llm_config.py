"""
Phase 3 – LLM Configuration
Free local LLM via Ollama. Falls back to rule-based responses if Ollama is offline.
"""
import requests
from typing import Optional

OLLAMA_BASE_URL = "http://localhost:11434"
PREFERRED_MODELS = ["llama3.2", "llama3.2:3b", "mistral", "gemma2:2b", "llama2"]


def check_ollama_connection() -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def get_available_models() -> list:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        if r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        pass
    return []


def get_best_model() -> Optional[str]:
    available = get_available_models()
    if not available:
        return None
    for preferred in PREFERRED_MODELS:
        for avail in available:
            if preferred in avail:
                return avail
    return available[0]


def get_llm(model: Optional[str] = None, temperature: float = 0.15):
    """Return an Ollama LLM instance, or None if Ollama is unavailable."""
    if not check_ollama_connection():
        return None
    try:
        from langchain_ollama import OllamaLLM
        chosen = model or get_best_model()
        if not chosen:
            return None
        return OllamaLLM(model=chosen, temperature=temperature, base_url=OLLAMA_BASE_URL)
    except Exception as e:
        print(f"[LLM] Init error: {e}")
        return None


def ollama_generate(prompt: str, model: Optional[str] = None) -> str:
    """Direct Ollama REST call – bypasses LangChain for simple generations."""
    chosen = model or get_best_model()
    if not chosen:
        return ""
    try:
        r = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={"model": chosen, "prompt": prompt, "stream": False},
            timeout=120,
        )
        if r.status_code == 200:
            return r.json().get("response", "")
    except Exception as e:
        print(f"[LLM] Generate error: {e}")
    return ""
