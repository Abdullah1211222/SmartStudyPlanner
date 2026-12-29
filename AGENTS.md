# Project Development Guide

## Project
StudyMate | Smart Study Planner

## Technology
Python, Streamlit, Gemini API, Sentence Transformers, FAISS, BM25.

## Architecture
- app.py: Streamlit interface and application flow.
- utils/semantic_search.py: document chunking, embeddings and hybrid retrieval.
- utils/gemini_client.py: Gemini API integration and answer generation.
- utils/planner_agent.py: PEAS-based agent and CSP scheduling.
- utils/ai_assistant.py: AI assistant utilities.
- evaluate.py: retrieval and scheduling evaluation.

## Development Rules
- Preserve the existing project structure.
- Never commit API keys or secrets.
- Keep PDF page references in retrieved chunks.
- Do not claim unsupported features.
- Test changes before committing.
- Keep scanned-PDF OCR outside the project scope.
