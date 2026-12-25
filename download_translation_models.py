"""Run after accepting both model licenses on Hugging Face and logging in."""
from huggingface_hub import snapshot_download
for direction in ("indic-en", "en-indic"):
    snapshot_download("ai4bharat/indictrans2-" + direction + "-dist-200M")
print("Translation models downloaded.")
