#!/bin/bash
# ─────────────────────────────────────────
#  TubeBrief - Start Script
#  Run this once: bash start.sh
#  Then open: http://127.0.0.1:8000
# ─────────────────────────────────────────

echo ""
echo "🚀 Starting TubeBrief..."
echo ""

# Check .env exists
if [ ! -f ".env" ]; then
  echo "⚠️  No .env file found!"
  echo "   Copy .env.example to .env and add your Groq API key."
  echo "   Run: cp .env.example .env"
  echo ""
  exit 1
fi

# Install dependencies if needed
if ! python3 -c "import fastapi" 2>/dev/null; then
  echo "📦 Installing dependencies..."
  pip install -r requirements.txt
fi

echo "✅ Starting server at http://127.0.0.1:8000"
echo "   Press Ctrl+C to stop."
echo ""

uvicorn main:app --reload --host 127.0.0.1 --port 8000
