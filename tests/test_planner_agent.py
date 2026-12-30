
from datetime import date

from utils import planner_agent as planner


TODAY = date(2026, 12, 31)


def make_task(subject="AI", topic="Revision", due_date="2027-01-02",
              duration=90, priority="High", completed=False):
    return {
        "subject": subject,
        "topic": topic,
        "due_date": due_date,
        "duration": duration,
        "priority": priority,
        "completed": completed,
    }


def test_peas_contains_all_four_components():
    assert set(planner.PEAS) == {
        "Performance", "Environment", "Actuators", "Sensors"
    }


def test_observe_excludes_completed_tasks():
    tasks = [
        make_task(completed=True),
        make_task(completed=False),
    ]

    result = planner.observe(tasks, TODAY)

    assert len(result) == 1
    assert result[0]["name"] == "AI: Revision"


def test_observe_calculates_deadline_days():
    result = planner.observe(
        [make_task(due_date="2027-01-03")], TODAY
    )

    assert result[0]["last"] == 3


def test_observe_skips_invalid_tasks():
    tasks = [
        {"subject": "AI"},
        make_task(due_date="invalid-date"),
        make_task(duration="invalid"),
    ]

    assert planner.observe(tasks, TODAY) == []


def test_observe_limits_deadline_to_horizon():
    result = planner.observe(
        [make_task(due_date="2027-06-01")],
        TODAY,
        horizon=10,
    )

    assert result[0]["last"] == 9


def test_blocks_split_long_tasks():
    task = {
        "name": "AI: Revision",
        "minutes": 130,
        "last": 3,
        "priority": 0,
    }

    result = planner._blocks(task, 60)

    assert result == [
        ("AI: Revision", 60, 3),
        ("AI: Revision", 60, 3),
        ("AI: Revision", 10, 3),
    ]


def test_csp_respects_daily_capacity():
    blocks = [
        ("AI", 60, 1),
        ("Python", 60, 1),
        ("Math", 30, 1),
    ]

    result = planner.solve_csp(blocks, capacity=90)

    assert result is not None

    daily_load = {}
    for day, name, minutes in result:
        daily_load[day] = daily_load.get(day, 0) + minutes

    assert all(minutes <= 90 for minutes in daily_load.values())


def test_csp_returns_none_when_task_is_impossible():
    blocks = [("AI", 120, 0)]

    assert planner.solve_csp(blocks, capacity=60) is None


def test_csp_handles_empty_blocks():
    assert planner.solve_csp([], capacity=120) == []


def test_agent_rejects_overdue_tasks():
    tasks = [
        make_task(due_date="2026-12-30")
    ]

    plan, rejected = planner.agent_plan(tasks, 120, TODAY)

    assert plan == []
    assert rejected == [
        ("AI: Revision", "deadline has passed")
    ]


def test_agent_prioritizes_high_priority_tasks():
    tasks = [
        make_task("Math", "Practice", "2027-01-02", 60, "Low"),
        make_task("AI", "Revision", "2027-01-02", 60, "High"),
    ]

    plan, rejected = planner.agent_plan(tasks, 60, TODAY)

    assert rejected == []
    assert plan[0][1] == "AI: Revision"


def test_baseline_plan_schedules_tasks():
    tasks = [
        make_task("AI", "Revision", duration=60),
        make_task("Python", "Practice", duration=60),
    ]

    plan = planner.baseline_plan(tasks, 60, TODAY)

    assert len(plan) == 2
    assert plan[0][0] == 0
    assert plan[1][0] == 1


def test_on_time_counts_completed_deadline_schedules():
    tasks = [
        make_task("AI", "Revision", duration=60, due_date="2027-01-02")
    ]
    plan = [
        (0, "AI: Revision", 60)
    ]

    assert planner.on_time(tasks, plan, TODAY) == (1, 1)


def test_on_time_does_not_count_late_schedule():
    tasks = [
        make_task("AI", "Revision", duration=60, due_date="2027-01-01")
    ]
    plan = [
        (2, "AI: Revision", 60)
    ]

    assert planner.on_time(tasks, plan, TODAY) == (0, 1)


def test_plan_rows_formats_schedule_dates():
    plan = [
        (0, "AI: Revision", 60),
        (1, "Python: Practice", 30),
    ]

    rows = planner.plan_rows(plan, TODAY)

    assert rows == [
        {"Date": "Thu 31 Dec", "Task": "AI: Revision", "Minutes": 60},
        {"Date": "Fri 01 Jan", "Task": "Python: Practice", "Minutes": 30},
    ]
