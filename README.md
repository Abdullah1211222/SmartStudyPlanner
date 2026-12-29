# StudyMate | Smart Study Planner

StudyMate is an AI-powered study assistant developed using Python and Streamlit. It helps students manage PDF study materials, ask document-based questions, and organize study tasks using intelligent scheduling.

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
- Compare scheduling performance against an FCFS baseline.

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

The application architecture and workflow are documented in [FLOW.md](FLOW.md).

The main project structure is:

```text
SmartStudyPlanner/
├── utils/
│   ├── ai_assistant.py
│   ├── gemini_client.py
│   ├── planner_agent.py
│   └── semantic_search.py
├── app.py
├── evaluate.py
├── requirements.txt
├── README.md
├── EVALUATION.md
├── AGENTS.md
├── AI_USAGE.md
├── DECISIONS.md
├── FLOW.md
├── CONTRIBUTING.md
├── REFLECTION.md
├── .env.example
└── .gitignore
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

Create `.streamlit/secrets.toml` and add:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Never commit this file or a real API key to GitHub.

### 4. Run the application

```bash
streamlit run app.py
```

## Evaluation

The project includes an evaluation script for comparing CSP scheduling against a baseline and hybrid retrieval against keyword search.

Recorded experimental results and evaluation limitations are available in [EVALUATION.md](EVALUATION.md).

The current experiments show improvements in the tested scheduling scenarios, while hybrid retrieval matched the keyword baseline on the tested questions.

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

1. Abdullah Farrukh
2. Zain-ul-Abideen
3. Willay Ali

All three team members collaborated on the development, planning, testing and documentation of StudyMate.

## Author and Repository

**Abdullah Farrukh**

GitHub: https://github.com/Abdullah1211222

Repository: https://github.com/Abdullah1211222/SmartStudyPlanner