import streamlit as st
import requests
from PIL import Image
import io
import time

# Set up page config
st.set_page_config(
    page_title="LaTeX OCR Pro",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium UI Styling
st.markdown(
    """
    <style>
    /* Main Layout */
    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }
    
    /* Title and Headers */
    .gradient-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00C6FF 0%, #0072FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 5px;
    }
    
    .subtitle {
        font-size: 1.1rem;
        color: #8a99ad;
        margin-bottom: 30px;
    }
    
    /* Premium Glass Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        margin-bottom: 25px;
    }
    
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 50px;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 15px;
    }
    
    .status-online {
        background-color: rgba(46, 204, 113, 0.15);
        color: #2ecc71;
        border: 1px solid rgba(46, 204, 113, 0.3);
    }
    
    .status-offline {
        background-color: rgba(231, 76, 60, 0.15);
        color: #e74c3c;
        border: 1px solid rgba(231, 76, 60, 0.3);
    }

    .status-loading {
        background-color: rgba(241, 196, 15, 0.15);
        color: #f1c40f;
        border: 1px solid rgba(241, 196, 15, 0.3);
    }
    
    /* Code Blocks */
    .latex-code-container {
        background: #1d212a !important;
        border: 1px solid #2d3341;
        border-radius: 8px;
        padding: 15px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 1.05rem;
        color: #00E676;
        margin-top: 10px;
        margin-bottom: 10px;
    }
    
    /* Sidebar Customizations */
    .css-1639g7q {
        background-color: #161b22;
    }
    
    /* Micro-interactions */
    .stButton>button {
        background: linear-gradient(135deg, #00C6FF 0%, #0072FF 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 114, 255, 0.4);
    }
    </style>
    """,
    unsafe_allow_html=True
)

import os
API_URL = os.environ.get("BACKEND_API_URL", "http://localhost:8000")

# Sidebar Section
st.sidebar.markdown("### 🎓 LaTeX OCR Control Center")
st.sidebar.markdown("---")

# Health Check of Backend
backend_status = "offline"
backend_msg = "Cannot connect to API backend."
status_badge_class = "status-offline"

try:
    response = requests.get(f"{API_URL}/health", timeout=3)
    if response.status_code == 200:
        data = response.json()
        backend_status = data.get("status", "offline")
        if backend_status == "healthy":
            backend_msg = "Backend Online & Model Loaded"
            status_badge_class = "status-online"
        else:
            backend_msg = "Model Loading..."
            status_badge_class = "status-loading"
except Exception:
    pass

st.sidebar.markdown(
    f'<div class="status-badge {status_badge_class}">API: {backend_status}</div>', 
    unsafe_allow_html=True
)
st.sidebar.info(backend_msg)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📝 Instructions")
st.sidebar.write(
    "1. Upload a clear, cropped image of a handwritten or printed math formula.\n"
    "2. The AI will analyze the formula and convert it to LaTeX.\n"
    "3. View the rendered math in real-time, copy the LaTeX, or edit it if needed."
)

# Initialize Session States
if "history" not in st.session_state:
    st.session_state["history"] = []

if "editor_val" not in st.session_state:
    st.session_state["editor_val"] = ""

# Sidebar History Log
st.sidebar.markdown("---")
st.sidebar.markdown("### ⏳ Transcription History")
if st.session_state["history"]:
    for idx, hist in enumerate(reversed(st.session_state["history"])):
        if st.sidebar.button(f"Formula #{len(st.session_state['history']) - idx}", key=f"hist_{idx}"):
            st.session_state["editor_val"] = hist["latex"]
else:
    st.sidebar.caption("No history yet. Start transcribing!")

# Main Panel
st.markdown('<div class="gradient-title">LaTeX OCR Pro</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Convert handwritten math equations to clean, editable LaTeX using Qwen 3.5 Vision.</div>', unsafe_allow_html=True)

# Main Grid
col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 📤 Upload Math Image")
    
    uploaded_file = st.file_uploader(
        "Choose a formula image (PNG, JPG, JPEG)...",
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Equation", use_column_width=True)
        
        # Action button to trigger OCR
        trigger_ocr = st.button("✨ Transcribe Equation")
        
        if trigger_ocr:
            if backend_status != "healthy":
                st.error("API backend is not ready. Please verify it is running and the model is fully loaded.")
            else:
                with st.spinner("Analyzing image and transcribing LaTeX (running on CPU)..."):
                    try:
                        # Convert image to bytes
                        img_byte_arr = io.BytesIO()
                        image.save(img_byte_arr, format='PNG')
                        img_byte_arr = img_byte_arr.getvalue()
                        
                        files = {"file": ("image.png", img_byte_arr, "image/png")}
                        response = requests.post(f"{API_URL}/predict", files=files)
                        
                        if response.status_code == 200:
                            result = response.json()
                            if result.get("success"):
                                latex_out = result.get("latex", "")
                                st.session_state["editor_val"] = latex_out
                                st.session_state["history"].append({
                                    "timestamp": time.time(),
                                    "latex": latex_out
                                })
                                st.success("Transcribed successfully!")
                            else:
                                st.error("OCR returned unsuccessful response.")
                        else:
                            st.error(f"Error from API: {response.text}")
                    except Exception as e:
                        st.error(f"Failed to connect to API backend: {str(e)}")
    else:
        st.info("Please upload an image to begin.")
        
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 📊 Transcription & Render Output")
    
    # Render Latex Box
    st.markdown("#### Live Render Preview")
    rendered_latex = st.session_state["editor_val"]
    
    if rendered_latex:
        # Display LaTeX rendered view
        try:
            st.latex(rendered_latex)
        except Exception:
            st.warning("Render error: Check the LaTeX syntax.")
            
        st.markdown("---")
        st.markdown("#### Edit / Copy LaTeX Code")
        
        # Interactive Text area for manual tweaks
        edited_latex = st.text_area(
            "Modify the transcription below to correct errors:",
            value=st.session_state["editor_val"],
            height=100,
            key="latex_editor"
        )
        
        if edited_latex != st.session_state["editor_val"]:
            st.session_state["editor_val"] = edited_latex
            st.experimental_rerun()
            
        # Display Code Block copyable
        st.code(edited_latex, language="latex")
    else:
        st.caption("A preview of the transcribed and rendered math formula will appear here.")
        
    st.markdown('</div>', unsafe_allow_html=True)
