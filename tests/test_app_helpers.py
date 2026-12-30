
import ast
import json
import re
from datetime import date
from pathlib import Path

import pytest


@pytest.fixture
def app_helpers():
    """Load selected app.py helpers without starting the Streamlit UI."""

    source = Path("app.py").read_text(encoding="utf-8-sig")
    tree = ast.parse(source)

    function_names = {
        "clean_pdf_text",
        "build_page_chunks",
        "write_json",
        "format_task_date",
    }

    functions = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name in function_names
    ]

    assert {node.name for node in functions} == function_names

    module = ast.Module(body=functions, type_ignores=[])

    namespace = {
        "re": re,
        "json": json,
        "date": date,
        "create_chunks": lambda text: [text[:5], text[5:]],
    }

    exec(compile(module, "app.py", "exec"), namespace)

    return namespace


def test_clean_pdf_text_joins_broken_words(app_helpers):
    result = app_helpers["clean_pdf_text"](
        "inter-\nnational\nstudent"
    )

    assert result == "international student"


def test_clean_pdf_text_removes_excess_spaces(app_helpers):
    result = app_helpers["clean_pdf_text"](
        "  Study   smarter.  \n\n\nStay organized.  "
    )

    assert result == "Study smarter. \n\nStay organized."


def test_build_page_chunks_preserves_page_numbers(app_helpers):
    result = app_helpers["build_page_chunks"]([
        (2, "abcdefghij")
    ])

    assert result == [
        "[Page 2] abcde",
        "[Page 2] fghij",
    ]


def test_write_json_saves_valid_json(app_helpers, tmp_path):
    path = tmp_path / "record.json"
    data = {"name": "StudyMate", "count": 3}

    app_helpers["write_json"](path, data, indent=2)

    assert json.loads(path.read_text(encoding="utf-8")) == data
    assert not path.with_suffix(".tmp").exists()


def test_format_task_date_formats_valid_date(app_helpers):
    result = app_helpers["format_task_date"]("2026-12-31")

    assert result == "31 Dec 2026"


@pytest.mark.parametrize("value", ["invalid-date", "", None])
def test_format_task_date_handles_invalid_values(app_helpers, value):
    result = app_helpers["format_task_date"](value)

    assert result == value
