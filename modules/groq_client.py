import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

PRIMARY_MODEL = "qwen/qwen3.8-27b"
FALLBACK_MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b"]


def get_groq_api_key() -> str:
    """Read GROQ_API_KEY from environment or Streamlit Cloud secrets."""
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        try:
            import streamlit as st
            key = str(st.secrets.get("GROQ_API_KEY", "")).strip()
        except Exception:
            pass
    return key


def get_groq_client() -> Groq:
    """Create a Groq client lazily so missing secrets never crash app import."""
    api_key = get_groq_api_key()
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not configured. Add it to .env locally or Streamlit App Secrets."
        )
    return Groq(api_key=api_key)


def chat_completion(messages: list, max_tokens: int = 850, temperature: float = 0.7) -> str:
    """
    Call Groq chat completions safely within the 1000 OTPM free-tier limit,
    falling back to secondary models if rate-limited.
    """
    client = get_groq_client()
    safe_tokens = min(int(max_tokens), 850)

    try:
        resp = client.chat.completions.create(
            model=PRIMARY_MODEL,
            messages=messages,
            max_tokens=safe_tokens,
            temperature=temperature,
        )
        content = resp.choices[0].message.content
        if content:
            return content
    except Exception as primary_err:
        err_str = str(primary_err).lower()
        if "429" not in err_str and "rate_limit" not in err_str and "tokens" not in err_str:
            raise

    last_err = None
    for fb_model in FALLBACK_MODELS:
        try:
            resp = client.chat.completions.create(
                model=fb_model,
                messages=messages,
                max_tokens=max(safe_tokens, 1200),
                temperature=temperature,
            )
            content = resp.choices[0].message.content
            if content and content.strip():
                return content
        except Exception as e:
            last_err = e

    if last_err:
        raise last_err
    raise RuntimeError("AI model returned an empty response. Please try again in a moment.")
