from utils.semantic_search import (
    create_chunks,
    keyword_search,
    _plain,
    _cover_document,
)


def test_create_chunks_empty_text():
    assert create_chunks("") == []
    assert create_chunks("   ") == []


def test_create_chunks_normal_text():
    chunks = create_chunks(
        "Python is useful. Machine learning is powerful."
    )
    assert len(chunks) >= 1
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_create_chunks_long_text():
    text = " ".join(["Python"] * 400)
    chunks = create_chunks(text, chunk_size=100, overlap=20)

    assert len(chunks) > 1
    assert all(len(chunk.split()) <= 100 for chunk in chunks)


def test_page_label_removal():
    assert _plain("[Page 5] Python is useful.") == "Python is useful."


def test_keyword_search():
    chunks = [
        "Python is a programming language.",
        "Football is a popular sport.",
    ]

    results = keyword_search("Python programming", chunks)

    assert len(results) >= 1
    assert "Python" in results[0]["sentence"]


def test_keyword_search_empty_question():
    assert keyword_search("", ["Python is useful."]) == []


def test_cover_document_empty():
    assert _cover_document([]) == []


def test_cover_document_small_document():
    chunks = ["Python is useful.", "AI is interesting."]
    assert _cover_document(chunks) == chunks