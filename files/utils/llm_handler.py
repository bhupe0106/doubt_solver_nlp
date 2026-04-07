# -*- coding: utf-8 -*-
"""
llm_handler.py
──────────────
Handles all communication with the Groq API (llama-3.1-8b-instant).
Groq uses an OpenAI-compatible interface via https://api.groq.com/openai/v1
"""

import sys
import os

# Force UTF-8 output on Windows (fixes ascii codec errors)
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")

from openai import OpenAI, AuthenticationError, RateLimitError, APIStatusError, APIConnectionError

# ── Model config ──────────────────────────────────────────────────────────────
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
MODEL         = "llama-3.1-8b-instant"
MAX_TOKENS    = 1500
TEMPERATURE   = 0.65

SYSTEM_PROMPT = (
    "You are an expert academic tutor who explains concepts clearly "
    "and concisely to students. Always use structured formatting with "
    "numbered steps, bullet points, and bold key terms. Be encouraging "
    "and patient. Use simple language appropriate for the requested "
    "difficulty level."
)


def _safe_str(text: str) -> str:
    """Encode to UTF-8 and back to ensure no stray characters crash Windows."""
    return text.encode("utf-8", errors="replace").decode("utf-8", errors="replace")


def get_answer(prompt: str, api_key: str) -> tuple[str, str | None]:
    """
    Call Groq API with the given prompt.

    Returns
    -------
    (answer_text, None)       on success
    ("", error_message)       on failure
    """
    if not api_key or not api_key.strip():
        return "", "API key is missing. Please add your Groq API key in the sidebar."

    try:
        client = OpenAI(
            api_key=api_key.strip(),
            base_url=GROQ_BASE_URL,
        )

        # Strip non-ASCII from prompt to avoid Windows encoding issues
        safe_prompt = _safe_str(prompt)

        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": safe_prompt},
            ],
        )

        result = response.choices[0].message.content or ""
        return _safe_str(result.strip()), None

    except AuthenticationError:
        return "", "Invalid Groq API key. Get yours at console.groq.com"

    except RateLimitError:
        return "", "Rate limit hit. Please wait a moment and try again."

    except APIStatusError as e:
        return "", f"Groq API error ({e.status_code}): {e.message}"

    except APIConnectionError:
        return "", "Connection error. Please check your internet connection."

    except UnicodeEncodeError as e:
        return "", f"Encoding error: {str(e)} — try rephrasing without special characters."

    except Exception as e:
        return "", f"Unexpected error: {_safe_str(str(e))}"