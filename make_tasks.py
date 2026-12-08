"""Build tasks.csv: 60 tasks with answers computed by code."""
import csv
import random

import tools

random.seed(42)
rows = []


def add(category, task, expected, used):
    rows.append([len(rows) + 1, category, task, round(expected, 4), used])


for _ in range(15):
    a, b, c = (random.randint(100, 9999) for _ in range(3))
    add("calculator", f"What is {a} * {b} + {c}?", a * b + c, "calculator")

pairs = [("km", "mile"), ("ft", "m"), ("inch", "cm"), ("lb", "kg"), ("kg", "lb")]
for i in range(15):
    v, (f, t) = random.randint(2, 900), pairs[i % 5]
    add("converter", f"Convert {v} {f} to {t}.",
        tools.unit_converter(v, f, t)["result"], "unit_converter")

names = {"mean": "average", "min": "lowest", "max": "highest", "sum": "total"}
for column in ("marks", "attendance"):
    stats = tools.csv_summary("students.csv", column)["result"]
    for key, word in names.items():
        add("csv", f"In students.csv, what is the {word} {column}?",
            stats[key], "csv_summary")
    add("csv", f"How many {column} entries are in students.csv?",
        stats["count"], "csv_summary")

for i in range(10):
    a, b = random.randint(12, 99), random.randint(12, 99)
    add("multi", f"A rope is {a} * {b} feet long. What is that in metres?",
        a * b * 0.3048, "calculator+unit_converter")

for _ in range(10):
    column = random.choice(["marks", "attendance"])
    k = random.randint(13, 97)
    mean = tools.csv_summary("students.csv", column)["result"]["mean"]
    add("multi", f"Multiply the average {column} in students.csv by {k}.",
        mean * k, "csv_summary+calculator")
    
for _ in range(20):
    a, b = (random.randint(1000000, 9999999) for _ in range(2))
    c = random.randint(1000, 9999)
    add("hard", f"What is {a} * {b} - {c}? Give the exact integer.",
        a * b - c, "calculator")
    
with open("tasks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "category", "task", "expected", "tools"])
    w.writerows(rows)
print(len(rows), "tasks written")