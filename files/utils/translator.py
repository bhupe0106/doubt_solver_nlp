# -*- coding: utf-8 -*-
"""
translator.py
─────────────
LLM-based translation powered by Groq (llama-3.1-8b-instant).
Same API key reused. Preserves academic formatting across all 15 languages.
"""

from openai import OpenAI, AuthenticationError, RateLimitError, APIStatusError

# ── Supported target languages ────────────────────────────────────────────────
SUPPORTED_LANGUAGES: dict[str, str] = {
    "Tamil":            "Tamil",
    "Hindi":            "Hindi",
    "French":           "French",
    "Spanish":          "Spanish",
    "German":           "German",
    "Arabic":           "Arabic",
    "Mandarin Chinese": "Mandarin Chinese",
    "Japanese":         "Japanese",
    "Portuguese":       "Portuguese",
    "Bengali":          "Bengali",
    "Telugu":           "Telugu",
    "Kannada":          "Kannada",
    "Malayalam":        "Malayalam",
    "Urdu":             "Urdu",
    "Russian":          "Russian",
}

_GROQ_BASE_URL     = "https://api.groq.com/openai/v1"
_TRANSLATION_MODEL = "llama-3.1-8b-instant"
_MAX_TOKENS        = 2000


def _safe(text: str) -> str:
    return text.encode("utf-8", errors="replace").decode("utf-8", errors="replace")


def translate_text(
    text: str,
    target_language: str,
    prompt_key: str,
) -> tuple[str, str | None]:
    """
    Translate academic text into target_language using Groq.

    Returns (translated_text, None) on success, ("", error) on failure.
    """
    if not text.strip():
        return "", "Nothing to translate."
    if not prompt_key or not prompt_key.strip():
        return "", "API key missing for translation."

    lang_label = SUPPORTED_LANGUAGES.get(target_language, target_language)

    translation_prompt = (
        f"You are an expert academic translator.\n\n"
        f"Translate the following educational content into {lang_label}.\n\n"
        f"RULES:\n"
        f"- Preserve formatting: numbered lists, bullet points, **bold**, `code`\n"
        f"- Keep math formulas, variable names, and code in original form\n"
        f"- Only translate the natural language prose\n"
        f"- Use formal educational vocabulary\n\n"
        f"TEXT TO TRANSLATE:\n{_safe(text)}\n\n"
        f"Provide ONLY the translated text, no preamble."
    )

    try:
        client = OpenAI(api_key=prompt_key.strip(), base_url=_GROQ_BASE_URL)

        response = client.chat.completions.create(
            model=_TRANSLATION_MODEL,
            max_tokens=_MAX_TOKENS,
            messages=[
                {"role": "system", "content": "You are an expert academic translator."},
                {"role": "user",   "content": translation_prompt},
            ],
        )
        result = response.choices[0].message.content or ""
        return _safe(result.strip()), None

    except AuthenticationError:
        return "", "Invalid Groq API key."
    except RateLimitError:
        return "", "Rate limit reached. Try again in a moment."
    except APIStatusError as e:
        return "", f"Translation API error ({e.status_code}): {e.message}"
    except UnicodeEncodeError as e:
        return "", f"Encoding error during translation: {str(e)}"
    except Exception as e:
        return "", f"Translation failed: {_safe(str(e))}"


def detect_language(text: str) -> str:
    """Detect input language. Falls back to English on any failure."""
    try:
        from langdetect import detect
        code = detect(text)
        _CODE_MAP = {
            "ta": "Tamil",   "hi": "Hindi",   "fr": "French",  "es": "Spanish",
            "de": "German",  "ar": "Arabic",  "zh-cn": "Mandarin Chinese",
            "ja": "Japanese","pt": "Portuguese","bn": "Bengali",
            "te": "Telugu",  "kn": "Kannada", "ml": "Malayalam",
            "ur": "Urdu",    "ru": "Russian", "en": "English",
        }
        return _CODE_MAP.get(code, "English")
    except Exception:
        return "English"