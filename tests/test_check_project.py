
import pytest

import check_project


def test_check_project_passes_when_files_compile(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    files = [
        "app.py",
        "evaluate.py",
        "utils/ai_assistant.py",
        "utils/gemini_client.py",
        "utils/planner_agent.py",
        "utils/semantic_search.py",
    ]

    for filename in files:
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("value = 10\n", encoding="utf-8")

    check_project.main()

    output = capsys.readouterr().out

    assert "All project Python files compiled successfully." in output
    assert "PASS: app.py" in output


def test_check_project_detects_syntax_error(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    for filename in check_project.FILES:
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("value = 10\n", encoding="utf-8")

    (tmp_path / "app.py").write_text(
        "def broken_function(:\n",
        encoding="utf-8",
    )

    with pytest.raises(SystemExit) as error:
        check_project.main()

    assert error.value.code == 1

    output = capsys.readouterr().out
    assert "FAIL: app.py" in output


def test_check_project_detects_multiple_syntax_errors(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    for filename in check_project.FILES:
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("value = 10\n", encoding="utf-8")

    for filename in ["app.py", "evaluate.py"]:
        (tmp_path / filename).write_text(
            "def broken_function(:\n",
            encoding="utf-8",
        )

    with pytest.raises(SystemExit):
        check_project.main()

    output = capsys.readouterr().out

    assert "FAIL: app.py" in output
    assert "FAIL: evaluate.py" in output
