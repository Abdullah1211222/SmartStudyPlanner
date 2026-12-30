
import evaluate


def test_cases_contains_expected_questions():
    assert len(evaluate.CASES) == 7

    for question, page, expected in evaluate.CASES:
        assert question
        assert page > 0
        assert expected


def test_schedules_runs_all_scenarios(monkeypatch, capsys):
    calls = []

    def fake_baseline(tasks, capacity, today):
        calls.append(("baseline", len(tasks)))
        return []

    def fake_agent(tasks, capacity, today):
        calls.append(("agent", len(tasks)))
        return [], []

    def fake_on_time(tasks, plan, today):
        return 1, 2

    monkeypatch.setattr(evaluate, "baseline_plan", fake_baseline)
    monkeypatch.setattr(evaluate, "agent_plan", fake_agent)
    monkeypatch.setattr(evaluate, "on_time", fake_on_time)

    evaluate.schedules()

    output = capsys.readouterr().out

    assert "SCHEDULING" in output
    assert "urgent task entered last" in output
    assert "several deadlines" in output
    assert "overloaded" in output
    assert len(calls) == 6


def test_retrieval_uses_keyword_fallback(monkeypatch, capsys):
    class FakePage:
        def extract_text(self):
            return "Sample study document content."

    class FakeReader:
        def __init__(self, path):
            self.pages = [FakePage()]

    def fake_load_model():
        raise RuntimeError("Model unavailable")

    def fake_chunks(text):
        return [text]

    def fake_search(question, chunks, top_k):
        return [
            {"sentence": f"[Page {page}] Sample content"}
            for _, page, _ in evaluate.CASES
        ]

    monkeypatch.setattr(evaluate, "PdfReader", FakeReader)
    monkeypatch.setattr(evaluate, "load_model", fake_load_model)
    monkeypatch.setattr(evaluate, "create_chunks", fake_chunks)
    monkeypatch.setattr(evaluate, "keyword_search", fake_search)
    monkeypatch.setattr(evaluate, "find_relevant_sentences", fake_search)

    evaluate.retrieval("fake.pdf", False)

    output = capsys.readouterr().out

    assert "keyword fallback" in output
    assert "right page retrieved 7/7" in output
    assert "grounded correct" not in output
