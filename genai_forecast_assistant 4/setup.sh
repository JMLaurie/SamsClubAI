#!/usr/bin/env bash
# setup.sh — one-time setup for the GenAI Forecast Assistant

set -e
echo "=== GenAI Forecast Assistant Setup ==="

# 1. Python deps
echo "→ Installing Python dependencies..."
pip install -r requirements.txt

# 2. Ollama (free local LLM)
echo ""
echo "=== Ollama Setup (Free Local LLM) ==="
if ! command -v ollama &>/dev/null; then
  echo "→ Installing Ollama..."
  curl -fsSL https://ollama.ai/install.sh | sh
else
  echo "→ Ollama already installed."
fi

echo "→ Pulling llama3.2 model (~2GB, one-time download)..."
ollama pull llama3.2

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start the assistant:"
echo "  1. ollama serve          (in a separate terminal)"
echo "  2. streamlit run app.py"
