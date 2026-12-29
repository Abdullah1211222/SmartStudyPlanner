"""Run: python evaluate.py course.pdf [--answers]   (--answers needs GEMINI_API_KEY)"""
import os
import re
import sys
import time
from datetime import date, timedelta

from pypdf import PdfReader

from utils.planner_agent import agent_plan, baseline_plan, on_time
from utils.semantic_search import create_chunks, find_relevant_sentences, keyword_search, load_model

# (question, expected page, expected words) - written for the CCP brief
CASES = [
    ("How many students are in a team?", 1, "3"),
    ("Who teaches the course?", 1, "Maryam"),
    ("What is the minimum number of commits?", 6, "20"),
    ("How long should the recorded demonstration be?", 8, "2"),
    ("How many marks is technique depth worth?", 10, "40"),
    ("Which tools should the smart study planner explore?", 4, "FAISS"),
    ("Can API keys be included in the ZIP file?", 9, "not"),
]


def schedules():
    print("\nSCHEDULING (tasks on time: baseline vs CSP agent)")
    today = date(2027, 1, 1)
    def task(name, mins, days, priority="Medium"):
        return {"subject": name, "topic": "t", "duration": mins, "priority": priority,
                "due_date": (today + timedelta(days)).isoformat()}
    scenarios = {
        "urgent task entered last": [task("A", 240, 6), task("B", 120, 0, "High")],
        "several deadlines": [task("A", 180, 5), task("B", 120, 1), task("C", 60, 0)],
        "overloaded": [task("A", 120, 0), task("B", 120, 0, "High")],
    }
    for label, tasks in scenarios.items():
        base = on_time(tasks, baseline_plan(tasks, 120, today), today)
        plan, _ = agent_plan(tasks, 120, today)
        csp = on_time(tasks, plan, today)
        print(f"  {label}: {base[0]}/{base[1]} vs {csp[0]}/{csp[1]}")


def retrieval(path, answers):
    chunks = [f"[Page {n}] {c}" for n, page in enumerate(PdfReader(path).pages, 1)
              for c in create_chunks(page.extract_text() or "")]
    try:
        load_model()
        label = "hybrid RAG"
    except Exception:
        label = "keyword fallback (embedding model unavailable)"
    for name, search in (("keyword baseline", keyword_search), (label, find_relevant_sentences)):
        hits = correct = 0
        start = time.time()
        for question, page, expected in CASES:
            found = search(question, chunks, 5)
            hits += any(r["sentence"].startswith(f"[Page {page}]") for r in found)
            if answers:
                from utils.gemini_client import generate_answer
                context = "\n\n".join(r["sentence"] for r in found) or "No material."
                reply = generate_answer(question, context, os.environ["GEMINI_API_KEY"])
                correct += (expected.lower() in reply.lower()
                            and str(page) in re.findall(r"\d+", reply))
        print(f"  {name}: right page retrieved {hits}/{len(CASES)}, {time.time() - start:.1f}s"
              + (f", grounded correct {correct}/{len(CASES)}" if answers else ""))


if __name__ == "__main__":
    schedules()
    if len(sys.argv) > 1:
        print("\nRETRIEVAL")
        retrieval(sys.argv[1], "--answers" in sys.argv)