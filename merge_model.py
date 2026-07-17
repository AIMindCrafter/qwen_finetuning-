import torch
from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
from peft import PeftModel
import os
import shutil
from dotenv import load_dotenv

# Load Hugging Face credentials from env files
load_dotenv()
load_dotenv(os.path.expanduser("~/.env"))

# Enable high-speed hf-transfer downloading
try:
    import hf_transfer
    os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"
    print("🚀 Enabled high-speed hf-transfer downloading.")
except ImportError:
    pass


base_model_id = "unsloth/Qwen3.5-4B"
lora_path = "qwen_lora_finetuned"
output_path = "qwen_model_merged"

print("Step 1: Loading and saving processor...")
# Initialize processor. We load processor from local lora_path where it was saved.
# Since we upgraded transformers to 5.2.0+, it will recognize Qwen3VLProcessor/qwen3_5.
processor = AutoProcessor.from_pretrained(lora_path)
processor.save_pretrained(output_path)
print(f"Processor saved to {output_path}")

# Workaround for processor/preprocessor file names if needed
# AutoProcessor sometimes looks for preprocessor_config.json instead of processor_config.json
proc_config_src = os.path.join(output_path, "processor_config.json")
preproc_config_dst = os.path.join(output_path, "preprocessor_config.json")
if os.path.exists(proc_config_src):
    shutil.copyfile(proc_config_src, preproc_config_dst)
    print("Copied processor_config.json to preprocessor_config.json for compatibility.")

print("\nStep 2: Loading base model on CPU in bfloat16...")
# Loading in bfloat16 helps keep RAM usage around ~8GB, preventing OOM on 15GB CPU machine.
base_model = Qwen3_5ForConditionalGeneration.from_pretrained(
    base_model_id,
    torch_dtype=torch.bfloat16,
    device_map="cpu",
    low_cpu_mem_usage=True
)
print("Base model loaded.")

print("\nStep 3: Loading LoRA adapters...")
model = PeftModel.from_pretrained(base_model, lora_path)
print("LoRA adapters loaded.")

print("\nStep 4: Merging weights (merge_and_unload)...")
merged_model = model.merge_and_unload()
print("Weights merged.")

print(f"\nStep 5: Saving merged model to {output_path}...")
merged_model.save_pretrained(output_path)
print("Merged model saved successfully!")
