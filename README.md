# StudyMate | Smart Study Planner

StudyMate is an AI-powered study assistant built with Python and Streamlit. It helps students manage PDF study materials, ask document-based questions, and organize study tasks using intelligent scheduling.

## Features

### 1. PDF Document Management
- Upload and manage multiple PDF documents.
- Extract readable text page by page.
- Preserve original page references in document chunks.
- Store PDFs and metadata locally.
- Preview extracted document text.
- Delete documents and associated data.
- Restore saved documents after restarting the application.

### 2. AI Study Assistant
- Ask questions about uploaded PDF materials.
- Retrieve relevant content using hybrid search.
- Combine semantic similarity with lexical ranking.
- Use Sentence Transformers, FAISS and BM25.
- Generate document-grounded answers using Google Gemini.
- Display generated answers progressively.
- Maintain separate conversation histories for documents.
- Display retrieved sources and page references.

### 3. Intelligent Study Planner
- Create tasks with subjects and topics.
- Set deadlines, durations and priorities.
- Mark tasks as completed or delete them.
- Filter tasks and monitor study progress.
- Generate schedules using a Constraint Satisfaction Problem (CSP) approach.
- Respect daily study capacity and task deadlines.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- Google GenAI SDK
- Sentence Transformers
- FAISS
- BM25 (rank-bm25)
- Scikit-learn
- NumPy
- Pandas
- PyPDF

## Project Architecture

```text
SmartStudyPlanner/
├── .streamlit/
│   └── secrets.toml
├── data/
├── uploads/
├── utils/
│   ├── ai_assistant.py
│   ├── gemini_client.py
│   ├── planner_agent.py
│   └── semantic_search.py
├── app.py
├── evaluate.py
├── EVALUATION.md
├── AGENTS.md
├── AI_USAGE.md
├── DECISIONS.md
├── FLOW.md
├── CONTRIBUTING.md
├── REFLECTION.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Course Concept Mapping

| Course concept | Implementation |
|---|---|
| Intelligent Agents and PEAS | Task observation and planning agent |
| Constraint Satisfaction Problems | Deadline and daily-capacity scheduling |
| Language Models | Gemini-based answer generation |
| Retrieval-Augmented Generation | Retrieval of relevant PDF context before answer generation |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Abdullah1211222/SmartStudyPlanner.git
cd SmartStudyPlanner
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API key

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Never commit this file or a real API key to GitHub.

### 4. Run the application

```bash
streamlit run app.py
```

## Evaluation

The project includes an evaluation script:

```bash
python evaluate.py course.pdf
```

The evaluation compares CSP scheduling against a baseline and hybrid retrieval against keyword search.

See [EVALUATION.md](EVALUATION.md) for the recorded results and limitations.

## Data Storage

- `uploads/` stores uploaded PDF files.
- `data/` stores extracted document information, metadata, chat histories and study planner data.

Data is stored locally. Persistent storage must be configured separately when deploying the application.

## Limitations

- Scanned image-only PDFs without extractable text are not supported.
- Gemini requires a valid API key and internet access.
- Answer quality depends on document extraction and retrieval quality.
- The scheduling algorithm has a search-node limit.
- Evaluation uses a small set of test questions and manually designed scheduling scenarios.

## Project Team

- Abdullah Farrukh

Add the other team members' names here before final submission.

## Author

Abdullah Farrukh

GitHub: https://github.com/Abdullah1211222
