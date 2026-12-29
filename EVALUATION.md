# StudyMate Evaluation

## 1. Evaluation Objectives

The evaluation examines two major components:

1. Study scheduling using a Constraint Satisfaction Problem (CSP) agent.
2. PDF retrieval using hybrid semantic and lexical search.

The results are compared against simpler baseline approaches.

## 2. Scheduling Evaluation

### Methods

- Baseline: First Come, First Served scheduling, without deadline or priority consideration.
- StudyMate: Priority-aware CSP scheduling with backtracking and forward checking.

The CSP agent assigns study blocks to days while respecting daily available minutes and deadlines.

### Recorded Results

| Scenario | Baseline on-time tasks | CSP agent on-time tasks |
|---|---:|---:|
| Urgent task entered last | 1/2 | 2/2 |
| Several deadlines | 1/3 | 3/3 |
| Overloaded | 1/2 | 1/2 |
| Total | 3/7 | 6/7 |

Baseline success rate: 42.86%

CSP agent success rate: 85.71%

### Analysis

The CSP agent completed more tasks on time in the tested scenarios. It improved the aggregate on-time result from 3/7 to 6/7.

Both approaches performed equally in the overloaded scenario. This demonstrates that CSP cannot make an infeasible workload feasible when available capacity is insufficient.

The evaluation is limited to three manually designed scenarios and does not establish performance on every possible student workload.

## 3. Retrieval Evaluation

### Methods

- Baseline: Keyword search.
- StudyMate: Hybrid retrieval combining Sentence Transformer embeddings, FAISS similarity search and BM25 lexical ranking.

Seven questions were evaluated against a course PDF. The evaluation checked whether the retrieved results contained the expected source page.

### Recorded Results

| Retrieval method | Correct-page retrieval |
|---|---:|
| Keyword baseline | 7/7 (100%) |
| Hybrid retrieval | 7/7 (100%) |

### Analysis

Both methods retrieved the expected page for all seven test questions.

The hybrid method matched the keyword baseline on this test set. These results do not demonstrate a retrieval-accuracy improvement, but they show that hybrid retrieval successfully handled the tested questions.

The first hybrid retrieval run took approximately 5.3 seconds, including model loading. This is not a controlled speed comparison because the keyword baseline does not require loading an embedding model.

## 4. Limitations

- Only seven retrieval questions were tested.
- Only one course PDF was used in the recorded retrieval evaluation.
- Correct-page retrieval does not guarantee that every generated answer is factually correct.
- Scheduling was evaluated using three manually designed scenarios.
- The scheduling solver has a search-node limit.
- More documents, questions and workload scenarios are needed for stronger conclusions.

## 5. Further Evaluation

Future evaluation should include:
- A larger retrieval question dataset.
- More documents and different document structures.
- Manual verification of generated answer accuracy and citations.
- More scheduling scenarios with different priorities, deadlines and capacities.
- Runtime measurements after model warm-up.

## 6. Reproduction

Run scheduling evaluation:

```bash
python evaluate.py
```

Run retrieval evaluation:

```bash
python evaluate.py course.pdf
```

Optional Gemini answer evaluation:

```bash
python evaluate.py course.pdf --answers
```

The answer evaluation requires `GEMINI_API_KEY` to be available in the environment expected by the evaluation script.

Review generated answers manually because the automated answer check is approximate.
