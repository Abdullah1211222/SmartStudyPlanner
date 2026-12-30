# StudyMate – Submission Guide

## Project Overview

StudyMate is an AI-powered study assistant designed to help students understand their learning materials, retrieve relevant information from PDF documents, and organize their study activities.

## Project Structure

- `app.py` – Main Streamlit application.
- `utils/` – Core application modules.
- `utils/ai_assistant.py` – AI study assistant functionality.
- `utils/gemini_client.py` – Gemini API integration.
- `utils/planner_agent.py` – Study planning functionality.
- `utils/semantic_search.py` – Document retrieval and semantic search.
- `evaluate.py` – Evaluation script.
- `requirements.txt` – Project dependencies.
- `.env.example` – Example environment configuration.

## Installation

1. Install Python 3.10 or later.
2. Clone or extract the project repository.
3. Create and activate a virtual environment.
4. Install dependencies:

   `pip install -r requirements.txt`

5. Configure the required Gemini API credentials using Streamlit secrets.

## Running the Application

Execute:

`streamlit run app.py`

The application will open in your browser.

## Main Features

- PDF document uploading and processing.
- AI-powered question answering.
- Semantic document retrieval.
- Study planning and task management.
- Document and chat persistence.
- Evaluation support.

## Security and Privacy

- API credentials must remain private.
- Uploaded documents and application data are excluded from the public repository.
- Never commit private API keys or sensitive user information.

## Submission Contents

The submission archive includes the application source code, utility modules, dependency requirements, and project documentation.

The demonstration video presents the application's main functionality and workflow.

## Conclusion

StudyMate combines document retrieval, AI-assisted learning, and study planning in one application to support a more organized and interactive learning experience.