from pathlib import Path

REQUIRED_FILES = [
    "app.py",
    "requirements.txt",
    "README.md",
    "evaluate.py",
    "utils/ai_assistant.py",
    "utils/gemini_client.py",
    "utils/planner_agent.py",
    "utils/semantic_search.py",
]

def main():
    missing = []

    print("StudyMate Project Health Check\n")

    for filename in REQUIRED_FILES:
        if Path(filename).is_file():
            print(f"[PASS] {filename}")
        else:
            print(f"[FAIL] {filename}")
            missing.append(filename)

    if missing:
        print(f"\n{len(missing)} required file(s) missing.")
        raise SystemExit(1)

    print("\nAll required project files are present.")

if __name__ == "__main__":
    main()