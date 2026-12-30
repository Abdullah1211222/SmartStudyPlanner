
import pytest

import health_check


def test_health_check_passes_when_all_files_exist(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    for filename in health_check.REQUIRED_FILES:
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()

    health_check.main()

    output = capsys.readouterr().out

    assert "All required project files are present." in output
    assert "[PASS] app.py" in output


def test_health_check_fails_when_file_is_missing(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as error:
        health_check.main()

    assert error.value.code == 1

    output = capsys.readouterr().out
    assert "[FAIL] app.py" in output
    assert "required file(s) missing" in output


def test_health_check_detects_multiple_missing_files(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    for filename in health_check.REQUIRED_FILES[2:]:
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()

    with pytest.raises(SystemExit):
        health_check.main()

    output = capsys.readouterr().out

    assert "[FAIL] app.py" in output
    assert "[FAIL] requirements.txt" in output
    assert "2 required file(s) missing." in output
