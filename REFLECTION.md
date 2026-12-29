# Project Reflection

## Learning outcomes
StudyMate combines several course concepts:
- Intelligent agents and PEAS.
- Constraint satisfaction problems.
- Language models.
- Retrieval-augmented generation.

## Challenges
Important development challenges included PDF text extraction,
persistent document storage, retrieval quality, page references
and scheduling under multiple constraints.

## Evaluation reflection
In the three scheduling scenarios, the baseline completed 3 of 7
tasks on time, while the CSP agent completed 6 of 7.

In the seven retrieval questions, both keyword search and hybrid
retrieval found the correct page in all seven cases.

These results show improved scheduling in the tested scenarios,
but no measured retrieval advantage over the keyword baseline.

## Limitations
The scheduling evaluation uses a small set of manually designed
scenarios. Retrieval evaluation uses only seven questions.
More diverse documents and test cases are needed.

## Future improvements
- Expand evaluation datasets.
- Improve retrieval evaluation.
- Test answer grounding more extensively.
- Improve scheduling scalability.
