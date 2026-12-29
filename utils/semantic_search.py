import re

import numpy as np
import streamlit as st


@st.cache_resource(show_spinner=False)
def load_model():
    """Load the embedding model once."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


@st.cache_data(show_spinner=False, max_entries=32)
def get_embeddings(chunks):
    """Cache normalized document embeddings."""
    if not chunks:
        return np.empty((0, 384), dtype=np.float32)

    model = load_model()

    embeddings = model.encode(
        list(chunks),
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
        batch_size=32
    )

    return np.asarray(embeddings, dtype=np.float32)


def create_chunks(text, chunk_size=150, overlap=30):
    """Split text into overlapping chunks."""
    if not text or not text.strip():
        return []

    chunk_size = max(1, int(chunk_size))
    overlap = max(0, min(int(overlap), chunk_size - 1))

    sentences = re.split(r"(?<=[.!?])\s+", text)

    chunks = []
    current_chunk = []
    current_word_count = 0

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        words = sentence.split()

        # Text without punctuation (tables, lists) must still be split.
        if len(words) > chunk_size:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk, current_word_count = [], 0
            step = chunk_size - overlap
            chunks.extend(
                " ".join(words[i:i + chunk_size])
                for i in range(0, len(words), step)
            )
            continue

        if current_word_count + len(words) > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))

            previous_words = " ".join(current_chunk).split()
            overlap_words = previous_words[-overlap:] if overlap else []

            current_chunk = [" ".join(overlap_words)] if overlap_words else []
            current_word_count = len(overlap_words)

        current_chunk.append(sentence)
        current_word_count += len(words)

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


_STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "what",
    "which", "who", "when", "where", "why", "how", "in",
    "on", "at", "to", "of", "for", "and", "or", "this",
    "that", "these", "those", "from", "with", "about",
    "please", "explain", "find", "give", "me", "my",
    "document", "can", "you", "tell", "pdf", "page"
}


def _plain(chunk):
    """Remove the page label before matching."""
    return re.sub(r"^\[Page \d+\] ", "", chunk)


def _cover_document(chunks, word_budget=12000):
    """All chunks if they fit, otherwise an even spread across the file."""
    total = sum(len(chunk.split()) for chunk in chunks)
    if total <= word_budget:
        return list(chunks)
    count = max(2, int(len(chunks) * word_budget / total))
    indexes = np.linspace(0, len(chunks) - 1, num=count, dtype=int)
    return [chunks[i] for i in indexes]


def keyword_search(question, chunks, top_k=5):
    """Keyword-based fallback search."""
    if not question or not chunks:
        return []

    question_words = {
        word
        for word in re.findall(r"\b\w+\b", question.lower())
        if word not in _STOP_WORDS
    }

    if not question_words:
        return []

    results = []

    for chunk in chunks:
        chunk_words = set(
            re.findall(r"\b\w+\b", _plain(chunk).lower())
        )

        matches = question_words.intersection(chunk_words)

        if matches:
            score = len(matches) / len(question_words)

            results.append({
                "sentence": chunk,
                "similarity": float(score)
            })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results[:max(1, int(top_k))]


_BROAD_QUERY_TERMS = (
    "summarize",
    "summary",
    "key points",
    "important points",
    "main points",
    "overview",
    "what is this document about",
    "explain the whole document",
    "important instructions",
    "extract the instructions",
    "all instructions",
    "important concepts",
    "key concepts",
    "pdf about",
    "document about"
)


def find_relevant_sentences(question, sentences, top_k=5):
    """Find relevant document chunks using semantic similarity."""
    if not question or not question.strip() or not sentences:
        return []

    top_k = max(1, int(top_k))
    question_lower = question.lower()

    # Broad requests sample the document from beginning to end.
    if any(term in question_lower for term in _BROAD_QUERY_TERMS):
        selected = _cover_document(sentences)

        return [
            {"sentence": chunk, "similarity": 1.0}
            for chunk in selected
        ]

    try:
        model = load_model()

        document_embeddings = get_embeddings(tuple(map(_plain, sentences)))

        if document_embeddings.size == 0:
            return []

        question_embedding = model.encode(
            [question],
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True
        )[0]

        try:
            import faiss  # vector index; NumPy is the fallback
            index = faiss.IndexFlatIP(document_embeddings.shape[1])
            index.add(document_embeddings)
            values, ids = index.search(question_embedding[None, :], len(sentences))
            similarities = np.zeros(len(sentences), dtype=np.float32)
            similarities[ids[0]] = values[0]
        except ImportError:
            similarities = document_embeddings @ question_embedding

        # Hybrid ranking: meaning plus exact words (names, numbers, codes).
        keyword_scores = {
            item["sentence"]: item["similarity"]
            for item in keyword_search(question, sentences, len(sentences))
        }
        lexical = np.array([keyword_scores.get(c, 0.0) for c in sentences])
        try:
            from rank_bm25 import BM25Okapi
            words = lambda text: re.findall(r"\w+", text.lower())
            bm25 = BM25Okapi([words(_plain(c)) for c in sentences]).get_scores(
                [w for w in words(question) if w not in _STOP_WORDS]
            )
            if bm25.max() > 0:
                lexical = np.clip(bm25 / bm25.max(), 0, 1)
        except ImportError:
            pass
        scores = similarities + 0.3 * lexical
        best_indexes = np.argsort(scores)[::-1][:max(top_k, 8)]

        results = [
            {
                "sentence": sentences[int(index)],
                "similarity": float(similarities[index])
            }
            for index in best_indexes
        ]

        # Avoid sending completely unrelated chunks to Gemini.
        return [
            result for result in results
            if result["similarity"] >= 0.20
            or keyword_scores.get(result["sentence"], 0) >= 0.5
        ]

    except Exception:
        return keyword_search(question, sentences, top_k)