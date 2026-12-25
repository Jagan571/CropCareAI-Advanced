"""CropCare AI local Ollama + multilingual translation service."""

from __future__ import annotations
import traceback
import json
import logging
import os
import re
import time
import urllib.request
from typing import Any, Dict, List, Optional

from django.conf import settings

from .disease_kb import format_kb_context, humanize_label

logger = logging.getLogger(__name__)

LANGUAGES = ["English", "Telugu", "Hindi", "Tamil", "Kannada"]

LANG_META = {
    "English": {"iso": "en", "bcp47": "en-IN", "native": "English", "short": "EN"},
    "Telugu": {"iso": "te", "bcp47": "te-IN", "native": "తెలుగు", "short": "TE"},
    "Hindi": {"iso": "hi", "bcp47": "hi-IN", "native": "हिन्दी", "short": "HI"},
    "Tamil": {"iso": "ta", "bcp47": "ta-IN", "native": "தமிழ்", "short": "TA"},
    "Kannada": {"iso": "kn", "bcp47": "kn-IN", "native": "ಕನ್ನಡ", "short": "KN"},
}

SCRIPT_RANGES = {
    "Telugu": (0x0C00, 0x0C7F),
    "Hindi": (0x0900, 0x097F),
    "Tamil": (0x0B80, 0x0BFF),
    "Kannada": (0x0C80, 0x0CFF),
}

_MODELS_CACHE = {"ts": 0.0, "models": []}
_CACHE_TTL_SEC = 30.0


def _ollama_base_url() -> str:
    return getattr(
        settings,
        "OLLAMA_BASE_URL",
        os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
    ).rstrip("/")


def _chat_model_preference() -> str:
    return getattr(
        settings,
        "OLLAMA_CHAT_MODEL",
        os.environ.get("OLLAMA_CHAT_MODEL", "qwen2.5:3b"),
    )


def list_ollama_models(force_refresh: bool = False) -> List[str]:
    """Return installed local Ollama model names."""

    now = time.time()

    if not force_refresh and (
        now - _MODELS_CACHE["ts"]
    ) < _CACHE_TTL_SEC:
        return list(_MODELS_CACHE["models"])

    try:
        req = urllib.request.Request(
            f"{_ollama_base_url()}/api/tags",
            method="GET",
        )

        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.load(resp)

        names = [
            m["name"]
            for m in data.get("models", [])
            if m.get("name")
        ]

        _MODELS_CACHE["ts"] = now
        _MODELS_CACHE["models"] = names

        return list(names)

    except Exception:
        _MODELS_CACHE["ts"] = now
        _MODELS_CACHE["models"] = []
        return []


def select_chat_model(
    installed: Optional[List[str]] = None,
) -> str:

    if installed is None:
        installed = list_ollama_models()

    pref = _chat_model_preference()

    if not installed or pref in installed:
        return pref

    for candidate in (
        "qwen2.5:3b",
        "qwen3:4b",
        "gemma3:4b",
        "llama3.2:3b",
    ):
        if candidate in installed:
            return candidate

    return pref

def select_local_translator_model(
    installed: Optional[List[str]] = None,
) -> str:
    """Return the translation backend used by CropCare AI."""

    return "IndicTrans2 (Local)"
def strip_thinking(text: str) -> str:
    """Remove reasoning blocks from AI responses."""

    cleaned = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    cleaned = re.sub(
        r"<think>.*$",
        "",
        cleaned,
        flags=re.DOTALL | re.IGNORECASE,
    )

    cleaned = re.sub(
        r"</?think>",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    return cleaned.strip()


def clean_ai_text(text: str) -> str:
    """Remove repeated lines and unnecessary whitespace."""

    text = strip_thinking(text)

    out_lines = []
    seen_last = ""

    for line in text.splitlines():
        norm = line.strip()

        if norm and norm == seen_last:
            continue

        out_lines.append(line.rstrip())
        seen_last = norm

    result = "\n".join(out_lines)

    return re.sub(r"\n{3,}", "\n\n", result).strip()


def has_target_script(
    text: str,
    language: str,
    min_ratio: float = 0.50,
) -> bool:

    rng = SCRIPT_RANGES.get(language)

    if not rng or not text:
        return True

    lo, hi = rng

    for ch in text:
        cp = ord(ch)

        if (
            0x3040 <= cp <= 0x30FF
            or 0x4E00 <= cp <= 0x9FFF
            or 0xAC00 <= cp <= 0xD7AF
            or 0x0400 <= cp <= 0x04FF
            or 0x0600 <= cp <= 0x06FF
        ):
            return False

    letters = [ch for ch in text if ch.isalpha()]

    if not letters:
        return False

    in_script = sum(
        1 for ch in letters if lo <= ord(ch) <= hi
    )

    return in_script / len(letters) >= min_ratio


def _is_mostly_english(text: str) -> bool:

    letters = [ch for ch in text if ch.isalpha()]

    if not letters:
        return True

    ascii_letters = sum(
        1 for ch in letters if ord(ch) < 128
    )

    return ascii_letters / len(letters) >= 0.7


def _ollama_chat(
    model: str,
    messages: List[Dict[str, str]],
    *,
    num_predict: int = 280,
    temperature: float = 0.25,
    num_ctx: int = 2048,
    timeout: int = 120,
) -> str:

    payload: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": temperature,
            "num_predict": num_predict,
            "num_ctx": num_ctx,
            "repeat_penalty": 1.15,
        },
    }

    if "qwen3" in model.lower():
        payload["think"] = False

    req = urllib.request.Request(
        f"{_ollama_base_url()}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    started = time.monotonic()
    print(f"[AI] Ollama request started: {model}", flush=True)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    print(f"[AI] Ollama response received in {time.monotonic() - started:.2f}s", flush=True)

    content = (data.get("message") or {}).get("content", "")

    return clean_ai_text(content)


def _build_system_prompt(
    *,
    farmer_name: str = "",
    farmer_crops: Optional[List[str]] = None,
    scan_context: str = "",
    language: str = "English",
) -> str:

    crops_str = (
        ", ".join(farmer_crops)
        if farmer_crops
        else "Not specified"
    )

    parts = [
        "You are CropCare AI, a trustworthy agricultural assistant "
        "helping Indian farmers.",

        "Answer in simple, clear English using short sentences.",

        f"Farmer name: {farmer_name or 'Not specified'}.",

        f"Farmer's saved crops: {crops_str}.",

        "Rules:",

        "- Use the supplied crop context when relevant.",

        "- Never invent disease names or unsupported treatments.",

        "- Never provide specific chemical pesticide dosages.",

        "- Recommend consulting a local agricultural officer or KVK "
        "before applying chemical treatments.",

        "- Image predictions are estimates, not confirmed diagnoses.",

        "- If confidence is below 60%, emphasize uncertainty.",

        "- Explain symptoms, possible causes, safe management "
        "and prevention when relevant.",

        "- Answer follow-up questions directly.",

        "- Keep responses concise and farmer-friendly.",

        "- Do not include internal reasoning or thinking.",
    ]

    if scan_context:
        parts.append("\nActive scan context:\n" + scan_context)
    else:
        parts.append(
            "\nNo leaf scan is attached. Suggest uploading a "
            "clear leaf photo when relevant."
        )

    return "\n".join(parts)


def _build_kb_fallback_answer(
    raw_label: str,
    confidence: Optional[float],
    user_question: str,
) -> str:

    if not raw_label:
        return (
            "The local AI service is unavailable. "
            "Please start Ollama and try again."
        )

    info = humanize_label(raw_label)

    conf_text = (
        f"{confidence:.1f}%"
        if confidence is not None
        else "unknown"
    )

    lines = [
        f"Disease Explanation: The leaf model screened this photo "
        f"as {info['display_name']} "
        f"(model score: {conf_text}, not a confirmed diagnosis). "
        f"{info['summary']}"
    ]

    if confidence is not None and confidence < 60.0:
        lines.append(
            "Uncertainty Note: Please take a clearer daylight "
            "close-up photo and confirm in the field."
        )

    if info["causes"]:
        lines.append(
            "Possible Causes: " + "; ".join(info["causes"]) + "."
        )

    if info["symptoms"]:
        lines.append(
            "Symptoms: " + "; ".join(info["symptoms"]) + "."
        )

    if info["management"]:
        lines.append(
            "Safe Management:\n- "
            + "\n- ".join(info["management"])
        )

    if info["prevention"]:
        lines.append(
            "Prevention:\n- "
            + "\n- ".join(info["prevention"])
        )

    lines.append(
        "Expert Check: Confirm this result with your local "
        "agricultural officer or KVK before treatment."
    )

    return "\n\n".join(lines)


_OFFLINE = {
    "English": (
        "The local AI is unavailable. "
        "Please start Ollama and try again."
    ),
    "Telugu": (
        "స్థానిక AI ప్రస్తుతం అందుబాటులో లేదు. "
        "Ollama ప్రారంభించి మళ్లీ ప్రయత్నించండి."
    ),
    "Hindi": (
        "स्थानीय AI अभी उपलब्ध नहीं है। "
        "Ollama शुरू करके फिर प्रयास करें।"
    ),
    "Tamil": (
        "உள்ளூர் AI இப்போது கிடைக்கவில்லை. "
        "Ollama-வைத் தொடங்கி மீண்டும் முயற்சிக்கவும்."
    ),
    "Kannada": (
        "ಸ್ಥಳೀಯ AI ಈಗ ಲಭ್ಯವಿಲ್ಲ. "
        "Ollama ಪ್ರಾರಂಭಿಸಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ."
    ),
}


def generate_assistant_reply(
    *,
    message,
    language,
    history_en,
    scan_label="",
    scan_confidence=None,
    has_new_image=False,
    farmer_name="",
    farmer_crops=None,
):
    """
    Generate agricultural advice in English using local Ollama.
    Translate the final answer using local IndicTrans2.
    """

    language = language if language in LANGUAGES else "English"

    start = time.monotonic()
    model = select_chat_model()
    print(f"[AI] Pipeline started: model={model}, language={language}", flush=True)

    query = (
        (message or "").strip()
        or "Explain the attached leaf scan and safe next steps."
    )

    query_en = query
    answer_en = ""
    backend = "none"
    used = False
    warning = ""

    try:
        # Step 1: Translate farmer question into English.
        if language != "English":

            from .indic_translation import translate
            print("[AI] Translating question to English...", flush=True)
            stage_start = time.monotonic()
            query_en = translate(query, language, "English")
            print(f"[AI] Question translation finished in {time.monotonic() - stage_start:.2f}s", flush=True)

            backend = "indictrans2"

            if not query_en or not query_en.strip():
                raise ValueError("Empty question translation")

        # Step 2: Get verified disease knowledge.
        context = (
            format_kb_context(scan_label, scan_confidence)
            if scan_label
            else ""
        )

        # Step 3: Prepare the system prompt.
        system = _build_system_prompt(
            farmer_name=farmer_name,
            farmer_crops=farmer_crops,
            scan_context=context[:1500],
            language=language,
        )

        msgs = [
            {"role": "system", "content": system}
        ]

        # Step 4: Preserve conversation history.
        for item in (history_en or [])[-4:]:

            role = item.get("role")
            content = (item.get("content") or "").strip()

            if role in ("user", "assistant") and content:
                msgs.append({
                    "role": role,
                    "content": content[:500],
                })

        msgs.append({
            "role": "user",
            "content": query_en[:1200],
        })

        # Step 5: Generate English answer using local Ollama.
        answer_en = _ollama_chat(
            model,
            msgs,
            num_predict=220,
            temperature=0.2,
            num_ctx=2048,
            timeout=120,
        )

        if not answer_en or not _is_mostly_english(answer_en):
            raise ValueError("Invalid English answer")

        used = True

        # Step 6: Translate English answer using IndicTrans2.
        if language == "English":
            answer = answer_en
        else:
            from .translation_service import translate_to_language
            print("[AI] Translating answer...", flush=True)
            stage_start = time.monotonic()
            answer = translate_to_language(
                answer_en,
                language,
            )

            print(f"[AI] Answer translation finished in {time.monotonic() - stage_start:.2f}s", flush=True)
            backend = "indictrans2"

        # Step 7: Validate the translated response.
        if not answer or not answer.strip():
            raise ValueError("Empty translated answer")

        if language != "English" and not has_target_script(
            answer,
            language,
            0.55,
        ):
            raise ValueError("Invalid translated answer")

    except Exception as exc:

        logger.exception(
            "CropCare assistant pipeline failed: %s",
            exc,
        )

        warning = (
            "Assistant or local translation unavailable. "
            "Check the Django terminal."
        )

        if language == "English" and scan_label:
            answer = _build_kb_fallback_answer(scan_label, scan_confidence, query)
        else:
            answer = _OFFLINE[language]
        print(f"[AI] Pipeline failed: {exc}", flush=True)
    print(f"[AI] Pipeline finished in {time.monotonic() - start:.2f}s", flush=True)
    return {
        "answer": answer,
        "answer_en": answer_en if used else "",
        "query_en": (
            query_en
            if backend != "none" or language == "English"
            else ""
        ),
        "model": model if used else "offline-notice",
        "used_ollama": used,
        "translation_backend": backend,
        "elapsed_seconds": round(
            time.monotonic() - start, 2
        ),
        "warning": warning,
    }