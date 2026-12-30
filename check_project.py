import py_compile
from pathlib import Path

FILES = [
    Path("app.py"),
    Path("evaluate.py"),
    Path("utils/ai_assistant.py"),
    Path("utils/gemini_client.py"),
    Path("utils/planner_agent.py"),
    Path("utils/semantic_search.py"),
]


def main():
    failed = []

    for file_path in FILES:
        try:
            py_compile.compile(
                str(file_path),
                doraise=True
            )
            print(f"PASS: {file_path}")
        except py_compile.PyCompileError as error:
            failed.append(file_path)
            print(f"FAIL: {file_path}")
            print(error)

    if failed:
        raise SystemExit(1)

    print("\nAll project Python files compiled successfully.")


if __name__ == "__main__":
    main()