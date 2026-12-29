# StudyMate – System Architecture and Workflow

## 1. System Architecture

```mermaid
flowchart TD
    A[Student] --> B[Streamlit User Interface]

    B --> C[Dashboard]
    B --> D[AI Study Assistant]
    B --> E[My Documents]
    B --> F[Study Planner]

    E --> G[PDF Processing - PyPDF]
    G --> H[Text Extraction and Page Labelling]
    H --> I[Document Chunking]

    I --> J[Semantic Search]
    J --> K[FAISS Vector Search]
    J --> L[BM25 Keyword Search]

    K --> M[Hybrid Retrieval]
    L --> M

    D --> M
    M --> N[Gemini AI]
    N --> O[Grounded Answer with Page References]
    O --> B

    F --> P[Planner Agent]
    P --> Q[CSP Scheduling]
    P --> R[FCFS Baseline]
    Q --> S[Task Schedule]
    R --> S

    G --> T[Local Document Storage]
    D --> U[Persistent Chat History]
    F --> V[Persistent Task Data]
```

## 2. Application Workflow

1. The student uploads a PDF through the Streamlit interface.
2. PyPDF extracts text and preserves page numbers.
3. Extracted text is divided into overlapping chunks.
4. The system stores document information locally.
5. The AI Study Assistant processes student questions.
6. Hybrid retrieval combines FAISS semantic search and BM25 keyword search.
7. Relevant document passages are sent to Gemini.
8. Gemini generates an answer grounded in the retrieved content.
9. The application displays the answer with document page references.
10. The Study Planner uses constraint-based scheduling and compares it with an FCFS baseline.

## 3. Main Components

| Component | Responsibility |
|---|---|
| Streamlit | User interface |
| PyPDF | PDF text extraction |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| BM25 | Keyword-based retrieval |
| Gemini API | AI answer generation |
| CSP | Constraint-based task scheduling |
| JSON | Local persistence |

## 4. Data and Privacy

Uploaded documents, chat histories, and planner data are stored locally. API credentials are kept outside version control. Scanned image-only PDFs are not supported because OCR is not included in this project.