
import pytest

from utils import gemini_client as gemini


def test_build_prompt_contains_question_and_context():
    prompt = gemini.build_prompt(
        "Explain Python",
        "[Page 1] Python is a programming language."
    )

    assert "Explain Python" in prompt
    assert "Python is a programming language." in prompt
    assert "ONLY the supplied document context" in prompt


def test_friendly_error_api_key():
    message = gemini._friendly_error("401 invalid API key")
    assert "authentication failed" in message.lower()


def test_friendly_error_quota():
    message = gemini._friendly_error("429 quota exceeded")
    assert "quota" in message.lower()


def test_friendly_error_timeout():
    message = gemini._friendly_error("Request timed out")
    assert "timed out" in message.lower()


def test_missing_api_key():
    with pytest.raises(ValueError, match="API key"):
        gemini.generate_answer("Question", "Document context", "")


def test_missing_context():
    with pytest.raises(ValueError, match="context"):
        gemini.generate_answer("Question", "", "fake-key")


def test_stream_missing_api_key():
    with pytest.raises(ValueError, match="API key"):
        list(gemini.generate_answer_stream("Question", "Context", ""))


def test_stream_missing_context():
    with pytest.raises(ValueError, match="context"):
        list(gemini.generate_answer_stream("Question", "", "fake-key"))


def test_generate_config():
    config = gemini._generate_config("gemini-3.5-flash-lite")

    assert config.max_output_tokens == 4096
    assert config.thinking_config.thinking_level == "MINIMAL"
