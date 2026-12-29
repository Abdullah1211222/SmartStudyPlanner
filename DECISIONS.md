# Design Decisions

## 1. Streamlit
Chosen to provide a Python-based interactive application.

## 2. Local document storage
PDFs and document metadata are stored locally using file hashes.
This supports document identification and persistence.

## 3. PDF extraction
PyPDF extracts readable PDF text. Page labels are retained in chunks
to support source references.

## 4. Hybrid retrieval
Sentence Transformers generate semantic embeddings.
FAISS performs vector similarity search.
BM25 contributes lexical relevance.

## 5. Gemini
Gemini generates student-friendly answers using retrieved document context.

## 6. CSP scheduling
A constraint satisfaction approach allocates study blocks across days
without exceeding daily available minutes or task deadlines.

## 7. Limitations
- Scanned image-only PDFs are not supported.
- Answer quality depends on extracted text and retrieved context.
- Scheduling search has a node limit.
- Local storage requires persistent storage when deployed.
