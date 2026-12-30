import ast
import hashlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def storage(tmp_path, monkeypatch):
    source = Path("app.py").read_text(encoding="utf-8-sig")
    tree = ast.parse(source)

    names = {
        "write_json",
        "list_saved_documents",
        "save_chat_history",
        "delete_saved_document",
    }

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]

    assert {node.name for node in functions} == names

    namespace = {
        "json": json,
        "Path": Path,
        "DATA_DIR": tmp_path / "data",
        "UPLOAD_DIR": tmp_path / "uploads",
    }

    namespace["DATA_DIR"].mkdir()
    namespace["UPLOAD_DIR"].mkdir()

    module = ast.Module(body=functions, type_ignores=[])
    exec(compile(module, "app.py", "exec"), namespace)

    return namespace


def test_chat_history_is_saved(storage):
    file_hash = "abc123"
    history = [{"role": "user", "content": "Explain AI"}]

    storage["save_chat_history"](file_hash, history, 1)

    path = storage["DATA_DIR"] / f"{file_hash}_chat.json"
    saved = json.loads(path.read_text(encoding="utf-8"))

    assert saved["chat_history"] == history
    assert saved["questions_asked"] == 1
    assert saved["file_hash"] == file_hash


def test_empty_hash_does_not_save_chat(storage):
    storage["save_chat_history"]("", [], 0)

    assert list(storage["DATA_DIR"].iterdir()) == []


def test_list_saved_documents_returns_valid_documents(storage):
    file_hash = "document123"

    (storage["DATA_DIR"] / f"{file_hash}.json").write_text(
        json.dumps({
            "file_hash": file_hash,
            "document_name": "Notes.pdf"
        }),
        encoding="utf-8"
    )

    (storage["UPLOAD_DIR"] / f"{file_hash}.pdf").write_bytes(b"PDF")

    documents = storage["list_saved_documents"]()

    assert len(documents) == 1
    assert documents[0]["file_hash"] == file_hash
    assert documents[0]["document_name"] == "Notes.pdf"


def test_list_saved_documents_ignores_missing_pdf(storage):
    (storage["DATA_DIR"] / "orphan.json").write_text(
        json.dumps({
            "file_hash": "missing",
            "document_name": "Missing.pdf"
        }),
        encoding="utf-8"
    )

    assert storage["list_saved_documents"]() == []


def test_delete_saved_document_removes_all_files(storage):
    file_hash = "delete123"

    for path in [
        storage["UPLOAD_DIR"] / f"{file_hash}.pdf",
        storage["DATA_DIR"] / f"{file_hash}.json",
        storage["DATA_DIR"] / f"{file_hash}_chat.json",
    ]:
        path.write_text("test", encoding="utf-8")

    storage["delete_saved_document"](file_hash)

    assert not (storage["UPLOAD_DIR"] / f"{file_hash}.pdf").exists()
    assert not (storage["DATA_DIR"] / f"{file_hash}.json").exists()
    assert not (storage["DATA_DIR"] / f"{file_hash}_chat.json").exists()


def test_delete_missing_document_does_not_fail(storage):
    storage["delete_saved_document"]("nonexistent")