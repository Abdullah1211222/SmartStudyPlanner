from functools import lru_cache

from google import genai
from google.genai import types
from google.genai import errors


MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash"
]


@lru_cache(maxsize=2)
def get_client(api_key):
    """Reuse the Gemini client."""
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=30000,
            retry_options=types.HttpRetryOptions(attempts=1)
        )
    )


def build_prompt(question, context):
    return f"""
You are StudyMate, an AI study assistant.

Answer using ONLY the supplied document context.

Rules:
1. Use simple, student-friendly language.
2. Do not invent facts.
3. Do not use outside information.
4. If the answer is unavailable in the context, say so.
5. Use numbered points for instructions.
6. Keep answers focused.
7. Use headings and bullets when helpful.
8. The context has [Page N] labels. After each point, cite its page, like (p. 3).
   Never cite a page number that is not in the labels.
9. For summaries, cover every major section from the first page to the last.

DOCUMENT CONTEXT:
{context}

STUDENT QUESTION:
{question}

Give a clear and helpful answer.
"""


def _friendly_error(error):
    error_text = str(error).lower() if error else ""

    if "401" in error_text or "api key" in error_text:
        return "Gemini authentication failed. Please check your API key."

    if "403" in error_text or "permission" in error_text:
        return "Gemini access was denied. Check your API permissions."

    if any(value in error_text for value in ("429", "quota", "rate limit")):
        return "Gemini API quota or rate limit reached. Please try later."

    if any(value in error_text for value in ("503", "502", "504", "overloaded")):
        return "Gemini is temporarily overloaded. Please try again."

    if "timeout" in error_text or "timed out" in error_text:
        return "Gemini request timed out. Please try again."

    if "connection" in error_text:
        return "Could not connect to Gemini. Check your internet connection."

    return f"Gemini could not generate an answer. Details: {error}"


def _generate_config(model_name):
    thinking_level = (
        "MINIMAL"
        if model_name == "gemini-3.5-flash-lite"
        else "LOW"
    )

    return types.GenerateContentConfig(
        max_output_tokens=4096,
        thinking_config=types.ThinkingConfig(
            thinking_level=thinking_level
        )
    )


def generate_answer(question, context, api_key):
    """Generate a complete answer."""
    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Check .streamlit/secrets.toml."
        )

    if not context or not context.strip():
        raise ValueError("No document context was found.")

    client = get_client(api_key)
    prompt = build_prompt(question, context)
    last_error = None

    for model_name in MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=_generate_config(model_name)
            )

            answer = response.text

            if answer and answer.strip():
                return answer.strip()

            last_error = RuntimeError("Gemini returned an empty response.")

        except errors.APIError as error:
            last_error = error

            if getattr(error, "code", None) in (400, 401, 403):
                break

        except Exception as error:
            last_error = error

    raise RuntimeError(_friendly_error(last_error))


def generate_answer_stream(question, context, api_key):
    """Generate an answer progressively."""
    if not api_key:
        raise ValueError("Gemini API key is missing.")

    if not context or not context.strip():
        raise ValueError("No document context was found.")

    client = get_client(api_key)
    prompt = build_prompt(question, context)
    last_error = None

    for model_name in MODELS:
        emitted_any_text = False

        try:
            response_stream = client.models.generate_content_stream(
                model=model_name,
                contents=prompt,
                config=_generate_config(model_name)
            )

            for response_chunk in response_stream:
                chunk_text = response_chunk.text

                if chunk_text:
                    emitted_any_text = True
                    yield chunk_text

            if emitted_any_text:
                return

            last_error = RuntimeError("Gemini returned an empty response.")

        except Exception as error:
            last_error = error

            # Never switch models after displaying part of an answer.
            if emitted_any_text:
                raise RuntimeError(_friendly_error(error)) from error

            if getattr(error, "code", None) in (400, 401, 403):
                break

    raise RuntimeError(_friendly_error(last_error))