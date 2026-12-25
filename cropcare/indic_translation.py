"""Local offline IndicTrans2 input translation service."""

from functools import lru_cache
from threading import Lock

CODES = {
    "English": "eng_Latn",
    "Telugu": "tel_Telu",
    "Hindi": "hin_Deva",
    "Tamil": "tam_Taml",
    "Kannada": "kan_Knda",
}

_lock = Lock()


@lru_cache(maxsize=2)
def _load(direction):
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    from IndicTransToolkit.processor import IndicProcessor

    name = f"ai4bharat/indictrans2-{direction}-dist-200M"

    tokenizer = AutoTokenizer.from_pretrained(
        name,
        trust_remote_code=True,
        local_files_only=True,
    )

    model = AutoModelForSeq2SeqLM.from_pretrained(
        name,
        trust_remote_code=True,
        local_files_only=True,
    )

    model.eval()

    processor = IndicProcessor(inference=True)

    return tokenizer, model, processor


def translate(text, source, target):
    text = (text or "").strip()

    if not text:
        return ""

    if source not in CODES or target not in CODES:
        raise ValueError("Unsupported language")

    if source == target:
        return text

    if source != "English" and target != "English":
        raise ValueError("Translate via English")

    direction = (
        "en-indic" if source == "English" else "indic-en"
    )

    import torch

    with _lock:
        tokenizer, model, processor = _load(direction)

        src = CODES[source]
        tgt = CODES[target]

        batch = processor.preprocess_batch(
            [text],
            src_lang=src,
            tgt_lang=tgt,
        )

        inputs = tokenizer(
            batch,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt",
        )

        with torch.inference_mode():
            tokens = model.generate(
                **inputs,
                max_new_tokens=180,
                num_beams=1,
                do_sample=False,
                use_cache=False,
            )

        decoded = tokenizer.batch_decode(
            tokens,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=True,
        )

        result = processor.postprocess_batch(
            decoded,
            lang=tgt,
        )[0].strip()

        if not result:
            raise ValueError("Translation returned empty text")

        return result