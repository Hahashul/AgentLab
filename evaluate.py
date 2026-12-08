"""Run all tasks in both modes and score them. Safe to stop and rerun."""
import json
import os
import re
import sys
import time

import pandas as pd

from logger import log_run

OUT = "results/scores.csv"
FORMAT = " End your reply with 'FINAL: <number>' without units."


def correct(answer, expected):
    found = re.findall(r"FINAL:\W*(-?[\d,]*\.?\d+)", str(answer))
    if not found:
        return False
    value = float(found[-1].replace(",", ""))
    limit = 0 if float(expected).is_integer() else 0.01
    return abs(value - expected) <= limit

tasks = pd.read_csv("tasks.csv").head(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)
done = pd.read_csv(OUT).to_dict("records") if os.path.exists(OUT) else []
seen = {(r["id"], r["mode"]) for r in done}
data = open("data/students.csv").read()
os.makedirs("results", exist_ok=True)

for t in tasks.itertuples():
    for mode in ("direct", "agent", "required"):
        use_tools = mode != "direct"
        if (t.id, mode) in seen:
            continue
        prompt = t.task + FORMAT
        if not use_tools and "students.csv" in t.task:
            prompt += "\nContents of students.csv:\n" + data  # fair baseline
        run = log_run(prompt, use_tools, mode == "required")
        if "rate_limit" in str(run.get("error", "")).lower():
            sys.exit("Rate limit hit. Wait a few minutes, then rerun.")
        used = {c["tool"] for c in json.loads(run.get("tool_calls", "[]"))}
        done.append({
            "id": t.id, "category": t.category, "mode": mode,
            "correct": correct(run.get("answer"), t.expected),
            "right_tools": used == set(t.tools.split("+")) if use_tools else None,
            "failed_calls": run.get("tool_results", "").count('\\"ok\\": false'),
            "tokens": run.get("tokens"), "seconds": run.get("seconds"),
            "error": run.get("error", ""),
        })
        pd.DataFrame(done).to_csv(OUT, index=False)
        print(t.id, mode, done[-1]["correct"])
        time.sleep(8)  # stay under per-minute limits

df = pd.DataFrame(done)
print(df.groupby(["category", "mode"])[["correct", "tokens", "seconds"]].mean())