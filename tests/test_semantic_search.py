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
def test_semantic_search_ranks_relevant_chunk(monkeypatch):
    import numpy as np
    import utils.semantic_search as search

    class FakeModel:
        def encode(self, texts, **kwargs):
            return np.array([[1.0, 0.0]], dtype=np.float32)

    chunks = ["First relevant topic.", "Second unrelated topic."]

    monkeypatch.setattr(search, "load_model", lambda: FakeModel())
    monkeypatch.setattr(
        search,
        "get_embeddings",
        lambda texts: np.array(
            [[1.0, 0.0], [0.0, 1.0]], dtype=np.float32
        ),
    )

    results = search.find_relevant_sentences(
        "completely different query", chunks, top_k=1
    )

    assert len(results) == 1
    assert results[0]["sentence"] == chunks[0]


def test_semantic_search_uses_keyword_fallback(monkeypatch):
    import utils.semantic_search as search

    def fail_model():
        raise RuntimeError("Simulated model failure")

    monkeypatch.setattr(search, "load_model", fail_model)

    chunks = [
        "Python is a programming language.",
        "Football is a popular sport.",
    ]

    results = search.find_relevant_sentences("Python", chunks)

    assert len(results) >= 1
    assert "Python" in results[0]["sentence"]