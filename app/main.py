from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
import os
import time
from dotenv import load_dotenv

# Load Hugging Face and Gemini credentials
load_dotenv()
load_dotenv(os.path.expanduser("~/.env"))

app = FastAPI(title="LaTeX OCR Backend", description="FastAPI service for transcribing math images to LaTeX.")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "qwen_model_merged"))

# Mode configuration
raw_key = os.environ.get("GEMINI_API_KEY", "")
GEMINI_API_KEY = raw_key.strip() if raw_key else None
USE_GEMINI = bool(GEMINI_API_KEY)

model = None
processor = None
is_model_loaded = False
gemini_client = None

@app.on_event("startup")
def load_model():
    global model, processor, is_model_loaded, gemini_client
    
    if USE_GEMINI:
        print("🚀 Using Gemini API fallback for LaTeX OCR...")
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            gemini_client = genai.GenerativeModel('gemini-2.5-flash')
            is_model_loaded = True
            print("Gemini API client configured successfully!")
        except Exception as e:
            print(f"FAILED to configure Gemini API: {str(e)}")
        return

    # Otherwise load local model
    print(f"Loading merged model from {MODEL_DIR}...")
    start_time = time.time()
    
    if not os.path.exists(MODEL_DIR):
        print(f"ERROR: Model directory {MODEL_DIR} does not exist. Please run merge_model.py first or define GEMINI_API_KEY in .env.")
        return
        
    try:
        import torch
        from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
        processor = AutoProcessor.from_pretrained(MODEL_DIR)
        model = Qwen3_5ForConditionalGeneration.from_pretrained(
            MODEL_DIR,
            torch_dtype=torch.bfloat16,
            device_map="cpu",
            low_cpu_mem_usage=True
        )
        is_model_loaded = True
        print(f"Model and processor loaded successfully in {time.time() - start_time:.2f} seconds!")
    except Exception as e:
        print(f"FAILED to load model: {str(e)}")

@app.get("/health")
def health_check():
    if is_model_loaded:
        mode_str = "Gemini API fallback" if USE_GEMINI else "Qwen 3.5 Vision LaTeX OCR (bfloat16)"
        return {"status": "healthy", "model": mode_str}
    else:
        return {"status": "loading", "message": "Model is still loading or failed to load."}

@app.post("/predict")
async def predict_latex(file: UploadFile = File(...)):
    global model, processor, is_model_loaded, gemini_client
    if not is_model_loaded:
        raise HTTPException(status_code=503, detail="Model is not loaded yet. Please try again in a few seconds.")
        
    try:
        # Read uploaded file as image
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")
        
    if USE_GEMINI:
        try:
            instruction = "Write the LaTeX representation for this image. Return ONLY the raw LaTeX string, without markdown formatting or code blocks."
            response = gemini_client.generate_content([image, instruction])
            latex_text = response.text.strip()
            
            # Clean up potential markdown formatting
            if latex_text.startswith("```latex"):
                latex_text = latex_text[8:]
            elif latex_text.startswith("```"):
                latex_text = latex_text[3:]
            if latex_text.endswith("```"):
                latex_text = latex_text[:-3]
            latex_text = latex_text.strip()
            
            # Clean up wrap in equation blocks if they exist like $$...$$
            if latex_text.startswith("$$") and latex_text.endswith("$$"):
                latex_text = latex_text[2:-2].strip()
            elif latex_text.startswith("$") and latex_text.endswith("$"):
                latex_text = latex_text[1:-1].strip()
                
            return {
                "success": True,
                "latex": latex_text
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Gemini Inference error: {str(e)}")

    # Local Qwen inference
    try:
        import torch
        instruction = "Write the LaTeX representation for this image."
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image"},
                    {"type": "text", "text": instruction}
                ]
            }
        ]
        
        # Apply template
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        
        # Process image and text
        inputs = processor(
            text=[text],
            images=image,
            padding=True,
            return_tensors="pt"
        )
        
        # Run inference
        with torch.no_grad():
            generated_ids = model.generate(**inputs, max_new_tokens=256)
            
        # Extract response
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        output_text = processor.batch_decode(
            generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
        )[0]
        
        return {
            "success": True,
            "latex": output_text.strip()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
