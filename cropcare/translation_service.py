import time
import torch
from functools import lru_cache
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
from IndicTransToolkit.processor import IndicProcessor

MODEL_NAME = "ai4bharat/indictrans2-en-indic-1B"

LANGUAGE_CODES = {
    "Telugu": "tel_Telu",
    "Hindi": "hin_Deva",
    "Tamil": "tam_Taml",
    "Kannada": "kan_Knda",
}


@lru_cache(maxsize=1)
def load_translation_model():
    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        trust_remote_code=True,
        revision="refs/pr/19"
    )

    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL_NAME,
        trust_remote_code=True,
        revision="refs/pr/19"
    )

    model.eval()

    processor = IndicProcessor(inference=True)

    return tokenizer, model, processor


def translate_to_language(text, language="Telugu"):

    if not text or not text.strip():
        return text

    if language == "English":
        return text

    if language not in LANGUAGE_CODES:
        raise ValueError("Unsupported language")

    target_lang = LANGUAGE_CODES[language]

    print(f"[TRANSLATION] Loading model for {language}...", flush=True)

    tokenizer, model, processor = load_translation_model()

    print("[TRANSLATION] Model ready.", flush=True)

    batch = processor.preprocess_batch(
        [text],
        src_lang="eng_Latn",
        tgt_lang=target_lang
    )

    inputs = tokenizer(
        batch,
        padding=True,
        truncation=True,
        return_tensors="pt"
    )
    print(f"[TRANSLATION] Generating {language} response...", flush=True)
    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_length=256,
            num_beams=1,
            use_cache=True
        )
        print("[TRANSLATION] Generation completed.", flush=True)

    decoded = tokenizer.batch_decode(
        outputs,
        skip_special_tokens=True
    )

    translations = processor.postprocess_batch(
        decoded,
        lang=target_lang
    )

    return translations[0]