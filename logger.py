"""Run a task both ways and append each run to results/runs.csv."""
import csv
import json
import os
import sys
from datetime import datetime

import agent

PATH = "results/runs.csv"
FIELDS = ["time", "model", "mode", "task", "answer", "tool_calls",
          "tool_results", "tokens", "seconds", "error"]


def log_run(task: str, use_tools: bool, require: bool = False) -> dict:
    row = {"time": datetime.now().isoformat(timespec="seconds"),
           "model": agent.MODEL, "mode": "required" if require else "agent" if use_tools else "direct",
           "task": task}
    try:
        out = agent.run(task, use_tools, require)
        for key in ("tool_calls", "tool_results"):
            out[key] = json.dumps(out[key])
        row.update(out)
    except Exception as e:  # failures are data too
        row["error"] = str(e)
    os.makedirs("results", exist_ok=True)
    new = not os.path.exists(PATH)
    with open(PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(row)
    return row


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "What is the average marks in students.csv?"
    for use_tools in (False, True):
        print(log_run(task, use_tools))