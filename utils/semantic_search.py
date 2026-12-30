import logging
import re

import numpy as np
import streamlit as st

logger = logging.getLogger(__name__)


@st.cache_resource(show_spinner=False)
def load_model():
    """Load the embedding model once."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


@st.cache_data(show_spinner=False, max_entries=32)
def get_embeddings(chunks):
    """Cache normalized document embeddings."""
    chunks_list = list(chunks) if chunks else []
    if not chunks_list:
        return np.empty((0, 384), dtype=np.float32)

    model = load_model()

    embeddings = model.encode(
        chunks_list,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
        batch_size=32,
    )

    return np.ascontiguousarray(embeddings, dtype=np.float32)


def create_chunks(text, chunk_size=150, overlap=30):
    """Split text into overlapping chunks."""
    if not text or not text.strip():
        return []

    chunk_size = max(1, int(chunk_size))
    overlap = max(0, min(int(overlap), chunk_size - 1))

    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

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

            step = max(1, chunk_size - overlap)
            chunks.extend(
                " ".join(words[i : i + chunk_size])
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
    "document", "can", "you", "tell", "pdf", "page",
}

_TOKEN_RE = re.compile(r"\b\w+\b")


def _plain(chunk):
    """Remove the page label before matching."""
    return re.sub(r"^\[Page \d+\]\s*", "", chunk)


def _cover_document(chunks, word_budget=12000):
    """All chunks if they fit, otherwise an even spread across the file."""
    if not chunks:
        return []

    total = sum(len(chunk.split()) for chunk in chunks)
    if total <= word_budget:
        return list(chunks)

    count = min(
        len(chunks),
        max(2, int(len(chunks) * word_budget / total)),
    )
    indexes = np.linspace(0, len(chunks) - 1, num=count, dtype=int)
    return [chunks[i] for i in indexes]


def keyword_search(question, chunks, top_k=5):
    """Keyword-based fallback search."""
    if not question or not chunks:
        return []

    question_words = {
        word
        for word in _TOKEN_RE.findall(question.lower())
        if word not in _STOP_WORDS
    }
    if not question_words:
        return []

    results = []
    for chunk in chunks:
        chunk_words = set(_TOKEN_RE.findall(_plain(chunk).lower()))
        matches = question_words.intersection(chunk_words)
        if matches:
            results.append({
                "sentence": chunk,
                "similarity": float(len(matches) / len(question_words)),
            })

    results.sort(key=lambda item: item["similarity"], reverse=True)
    return results[: max(1, int(top_k))]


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
    "document about",
)


def find_relevant_sentences(question, sentences, top_k=5, min_score=None):
    """Find relevant document chunks using hybrid semantic + lexical ranking."""
    if not question or not question.strip() or not sentences:
        return []

    sentences = list(sentences)
    n_docs = len(sentences)
    top_k = max(1, int(top_k))
    question_lower = question.lower()

    if any(term in question_lower for term in _BROAD_QUERY_TERMS):
        selected = _cover_document(sentences)
        return [{"sentence": chunk, "similarity": 1.0} for chunk in selected]

    try:
        model = load_model()
        plain_sentences = tuple(_plain(chunk) for chunk in sentences)
        document_embeddings = get_embeddings(plain_sentences)

        if document_embeddings.size == 0 or document_embeddings.shape[0] != n_docs:
            return keyword_search(question, sentences, top_k)

        question_embedding = np.ascontiguousarray(
            model.encode(
                [question],
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,
            )[0],
            dtype=np.float32,
        )

        dim = document_embeddings.shape[1]
        if question_embedding.shape[0] != dim:
            raise ValueError(
                f"Embedding dim mismatch: doc={dim}, query={question_embedding.shape[0]}"
            )

        try:
            import faiss

            index = faiss.IndexFlatIP(dim)
            index.add(document_embeddings)

            values, ids = index.search(question_embedding[None, :], n_docs)
            similarities = np.zeros(n_docs, dtype=np.float32)
            valid_mask = ids[0] >= 0
            similarities[ids[0][valid_mask]] = values[0][valid_mask]
        except ImportError:
            similarities = (document_embeddings @ question_embedding).astype(np.float32)

        keyword_hits = keyword_search(question, sentences, n_docs)
        keyword_scores = {
            item["sentence"]: item["similarity"] for item in keyword_hits
        }
        lexical = np.array(
            [keyword_scores.get(chunk, 0.0) for chunk in sentences],
            dtype=np.float32,
        )

        try:
            from rank_bm25 import BM25Okapi

            corpus = [_TOKEN_RE.findall(chunk.lower()) for chunk in plain_sentences]
            query_tokens = [
                word for word in _TOKEN_RE.findall(question.lower()) if word not in _STOP_WORDS
            ]

            if any(corpus) and query_tokens:
                bm25_scores = np.asarray(
                    BM25Okapi(corpus).get_scores(query_tokens),
                    dtype=np.float32,
                )
                max_bm25 = float(bm25_scores.max()) if bm25_scores.size else 0.0
                if max_bm25 > 0.0:
                    lexical = np.clip(bm25_scores / max_bm25, 0.0, 1.0)
        except ImportError:
            pass

        combined_scores = similarities + 0.3 * lexical
        best_indexes = np.argsort(combined_scores)[::-1][:top_k]

        results = []
        for idx in best_indexes:
            i = int(idx)
            chunk = sentences[i]
            sim = float(similarities[i])
            lex = float(lexical[i])
            kw = float(keyword_scores.get(chunk, 0.0))

            passes_threshold = (
                min_score is None
                or combined_scores[i] >= min_score
                or sim >= 0.20
                or kw >= 0.50
                or lex >= 0.75
            )
            if passes_threshold:
                results.append({
                    "sentence": chunk,
                    "similarity": sim,
                    "score": float(combined_scores[i]),
                })

        return results

    except Exception as exc:
        logger.warning("Hybrid retrieval failed, falling back to keyword search: %s", exc)
        return keyword_search(question, sentences, top_k)