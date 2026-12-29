# StudyMate Application Flow

## Document and AI Assistant Flow

1. Student uploads a PDF.
2. PyPDF extracts readable text page by page.
3. Text is cleaned and divided into chunks.
4. Original page labels are attached to chunks.
5. PDF and metadata are saved locally.
6. Student asks a question.
7. Semantic and lexical retrieval find relevant chunks.
8. Retrieved context is sent to Gemini.
9. Gemini generates a grounded answer.
10. The answer and source information are displayed.

## Study Planner Flow

1. Student creates study tasks.
2. The agent observes task details and deadlines.
3. Tasks are prioritized.
4. Study durations are divided into blocks.
5. CSP backtracking assigns blocks to available days.
6. Daily capacity and deadlines are checked.
7. The schedule and rejected tasks are displayed.

## Main Components

- app.py
- utils/semantic_search.py
- utils/gemini_client.py
- utils/planner_agent.py
- utils/ai_assistant.py
- evaluate.py
