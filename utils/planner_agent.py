"""Study planning agent: PEAS model plus a CSP scheduler."""
from datetime import date, timedelta

PEAS = {
    "Performance": "Tasks finished by their deadline; daily time limit never exceeded; high priority first",
    "Environment": "Saved study tasks, today's date and the student's available minutes per day",
    "Actuators": "Publish a day-by-day schedule; flag overdue or impossible tasks",
    "Sensors": "Task subject, topic, deadline, duration, priority and completion status",
}
RANK = {"High": 0, "Medium": 1, "Low": 2}


def observe(tasks, today=None, horizon=60):
    """Sensors: keep pending tasks and turn deadlines into day numbers."""
    today = today or date.today()
    percepts = []
    for task in tasks:
        if task.get("completed"):
            continue
        try:
            last = (date.fromisoformat(task["due_date"]) - today).days
            minutes = int(task["duration"])
        except (KeyError, TypeError, ValueError):
            continue
        percepts.append({
            "name": f"{task.get('subject', '')}: {task.get('topic', '')}",
            "last": min(last, horizon - 1), "minutes": minutes,
            "priority": RANK.get(task.get("priority"), 1),
        })
    return percepts


def _blocks(task, size):
    full, rest = divmod(task["minutes"], size)
    return [(task["name"], m, task["last"]) for m in [size] * full + [rest] if m]


def solve_csp(blocks, capacity, limit=20000):
    """Backtracking with forward checking.

    Variables: study blocks. Domains: days up to the deadline.
    Constraint: minutes on each day must not exceed capacity.
    """
    order = sorted(blocks, key=lambda b: (b[2], -b[1]))  # most constrained first
    if not order:
        return []
    load = [0] * (max(b[2] for b in order) + 1)
    chosen, nodes = [], 0

    def fits(block):
        return any(load[d] + block[1] <= capacity for d in range(block[2] + 1))

    def search(i):
        nonlocal nodes
        if i == len(order):
            return True
        name, minutes, last = order[i]
        for day in range(last + 1):
            nodes += 1
            if nodes > limit:
                return False
            if load[day] + minutes > capacity:
                continue
            load[day] += minutes
            chosen.append((day, name, minutes))
            if all(fits(b) for b in order[i + 1:]) and search(i + 1):
                return True
            load[day] -= minutes
            chosen.pop()
        return False

    return sorted(chosen) if search(0) else None


def agent_plan(tasks, capacity, today=None):
    """Decide and act: add tasks by priority while the CSP stays solvable."""
    accepted, plan, rejected = [], [], []
    for task in sorted(observe(tasks, today), key=lambda t: (t["priority"], t["last"])):
        if task["last"] < 0:
            rejected.append((task["name"], "deadline has passed"))
            continue
        trial = accepted + _blocks(task, min(60, capacity))
        solution = solve_csp(trial, capacity)
        if solution is None:
            rejected.append((task["name"], "no valid slot found before its deadline"))
        else:
            accepted, plan = trial, solution
    return plan, rejected


def baseline_plan(tasks, capacity, today=None):
    """Baseline: first come, first served, ignoring deadlines and priority."""
    plan, day, used = [], 0, 0
    for task in observe(tasks, today):
        for name, minutes, _ in _blocks(task, min(60, capacity)):
            if used + minutes > capacity:
                day, used = day + 1, 0
            plan.append((day, name, minutes))
            used += minutes
    return plan


def on_time(tasks, plan, today=None):
    """Count tasks whose every minute is scheduled by the deadline."""
    percepts = observe(tasks, today)
    good = sum(
        sum(m for d, n, m in plan if n == t["name"] and d <= t["last"]) >= t["minutes"]
        for t in percepts
    )
    return good, len(percepts)


def plan_rows(plan, today=None):
    today = today or date.today()
    return [
        {"Date": (today + timedelta(d)).strftime("%a %d %b"), "Task": n, "Minutes": m}
        for d, n, m in plan
    ]