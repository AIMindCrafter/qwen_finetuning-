# 🎓 LaTeX OCR Pro

An elegant, end-to-end web application that transcribes handwritten or printed math equation images into clean, editable, and copyable LaTeX code. The system uses a **Qwen 3.5 Vision (4B)** model fine-tuned via QLoRA, and features a dual-execution mode enabling either full offline local inference or instant, low-latency execution via the **Gemini API**.

---

## 🚀 Key Features

*   **Premium Interactive UI:** Beautiful glassmorphism dark-themed dashboard built with Streamlit.
*   **Live LaTeX Rendering:** Instant visual math preview of the transcribed equation in real-time.
*   **Transcription History:** Interactive sidebar log to recall, reuse, or edit previous formulas.
*   **Dual-Execution Modes:**
    *   **Gemini API Fallback (Recommended):** Instant CPU-friendly inference (~1s response time, zero RAM overhead).
    *   **Local Model Merge:** Full offline execution running your fine-tuned model on CPU (requires weight merging).
*   **Fully Dockerized:** Spin up both the FastAPI backend and Streamlit frontend in seconds using a single command.

---


<img width="1827" height="937" alt="projects_image (Edit)" src="https://github.com/user-attachments/assets/03a188ef-153e-4c88-be7d-c5790a9f66e2" />



## 🛠️ System Architecture

```
  ┌────────────────────────────────────────────────────────┐
  │                   Streamlit Frontend                   │
  │           (Dashboard UI, Canvas, History, Live Render) │
  └───────────────────────────┬────────────────────────────┘
                              │
                    HTTP POST │ Upload Image
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │                    FastAPI Backend                     │
  │                (Main REST API Handler)                 │
  └─────────────┬────────────────────────────┬─────────────┘
                │                            │
   if API key   │                            │ if local model
   configured   ▼                            ▼
  ┌──────────────────────────┐  ┌──────────────────────────┐
  │    Google Gemini API     │  │    Local Qwen Model      │
  │   (gemini-2.5-flash)     │  │  (Merged QLoRA weights)  │
  │  Fast CPU-friendly OCR   │  │   Offline CPU Inference  │
  └──────────────────────────┘  └──────────────────────────┘
```

---

## 📦 Local Installation & Setup

### Prerequisites

Ensure you have [Anaconda](https://www.anaconda.com/) or Miniconda installed on your system.

### 1. Environment Setup

Clone this repository and create the conda environment from the existing settings:

```bash
# Create and activate environment
conda create -n myenv python=3.11 -y
conda activate myenv

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Credentials

Create or open the `.env` file in the root directory and configure your keys:

```env
# Optional: Hugging Face Token (needed if running local model merge)
HF_TOKEN = "your_huggingface_token"

# Recommended: Gemini API Key (for instant serverless backend execution)
GEMINI_API_KEY = "your_gemini_api_key"
```

### 3. Launching the Application

Use the included shell helper script to start both servers gracefully:

```bash
chmod +x run.sh
./run.sh
```

*   **FastAPI Backend** starts on: `http://localhost:8000`
*   **Streamlit Frontend** starts on: `http://localhost:8501`

---

## 🐳 Docker Deployment (docker-compose)

You can build and start the entire stack using Docker in one command. 

Ensure you have configured `GEMINI_API_KEY` in your `.env` file for serverless inference inside the containers.

```bash
# Build and launch both containers
docker-compose up --build
```

*   **FastAPI backend container:** runs on port `8000`
*   **Streamlit frontend container:** runs on port `8501`

To shut down the containers:
```bash
docker-compose down
```

---

## 💾 Local Model Weight Merging (Optional)

If you prefer to run inference completely offline with your local QLoRA fine-tuned adapters, you must merge them into the base model first:

```bash
# Merges qwen_lora_finetuned adapters into unsloth/Qwen3.5-4B base model
python merge_model.py
```
*Note: Downloading the 9.3GB base model requires a stable internet connection and sufficient disk space. Running inference locally on CPU requires ~8GB of free RAM.*

---

## 🌐 Production Deployment Guide

### Deploying the Frontend to Streamlit Community Cloud
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and connect your repository.
3. In the advanced settings of the deployment:
   * Add the **Secrets** env variable: `BACKEND_API_URL` pointing to your deployed FastAPI backend (e.g. `https://your-backend-url.com`).
4. Click **Deploy**.

### Deploying the Backend to Hugging Face Spaces (Docker Space)
1. Create a new Space on [Hugging Face](https://huggingface.co/spaces) and choose the **Docker** SDK.
2. Push the FastAPI backend code to your Space's repository.
3. Set the space environment variable `GEMINI_API_KEY` in the space settings.
4. Your API endpoint will be served publicly under a Hugging Face subdomain.
