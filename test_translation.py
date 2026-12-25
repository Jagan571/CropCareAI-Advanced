import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
from IndicTransToolkit.processor import IndicProcessor

MODEL = "ai4bharat/indictrans2-en-indic-1B"

print("Loading translation model...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL, trust_remote_code=True
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL, trust_remote_code=True
)
model.eval()

processor = IndicProcessor(inference=True)

sentences = [
    "Your crop has a leaf disease.",
    "Remove the infected leaves.",
    "Avoid excessive watering."
]

batch = processor.preprocess_batch(
    sentences,
    src_lang="eng_Latn",
    tgt_lang="tel_Telu"
)

inputs = tokenizer(
    batch,
    padding=True,
    truncation=True,
    return_tensors="pt"
)

with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_length=128,
        num_beams=1,
        use_cache=False
    )

decoded = tokenizer.batch_decode(
    outputs, skip_special_tokens=True
)

translations = processor.postprocess_batch(
    decoded, lang="tel_Telu"
)

for english, telugu in zip(sentences, translations):
    print("English:", english)
    print("Telugu:", telugu)
    print()