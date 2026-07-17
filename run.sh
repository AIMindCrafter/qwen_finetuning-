#!/bin/bash

# Target environment python bin directory
PYTHON_ENV="/home/xeeshan/anaconda3/envs/myenv/bin"

# Function to handle shutdown of both processes gracefully
cleanup() {
    echo ""
    echo "Shutting down servers..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit 0
}

# Trap exit signals
trap cleanup EXIT INT TERM

echo "=========================================="
echo "🚀 Starting LaTeX OCR System..."
echo "=========================================="

# Check if model exists
if [ ! -d "qwen_model_merged" ]; then
    echo "⚠️ Warning: 'qwen_model_merged' directory not found!"
    echo "Please run: python merge_model.py first to merge the LoRA weights into the base model."
    echo "=========================================="
fi

echo "1. Launching FastAPI backend (Port 8000)..."
$PYTHON_ENV/uvicorn app.main:app --host 0.0.0.0 --port 8000 > fastapi.log 2>&1 &
BACKEND_PID=$!

echo "2. Launching Streamlit frontend (Port 8501)..."
$PYTHON_ENV/streamlit run app/ui.py &
FRONTEND_PID=$!

echo "Both processes started. Log file is at fastapi.log"
echo "Press Ctrl+C to stop both servers."
echo "=========================================="

# Wait for background processes to keep running
wait $BACKEND_PID $FRONTEND_PID
