"""Analyze synthetic battery measurements. Run with Python 3.9 or later."""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Fictional training limits, inclusive. Never use for production decisions.
LIMITS = {"ocv_v": (3.20, 3.40), "acir_mohm": (10, 20)}


def classify(row):
    """Keep invalid readings separate from measured failures."""
    problems = []
    for field, (low, high) in LIMITS.items():
        try:
            value = float(row[field])
        except (KeyError, TypeError, ValueError):
            return "INVALID"
        if not math.isfinite(value):
            return "INVALID"
        if not low <= value <= high:
            problems.append(field.split("_")[0].upper())
    return "+".join(problems) or "PASS"


def group_cells(rows):
    """Collect attempts by lot and cell, regardless of CSV row order."""
    cells = defaultdict(dict)
    for row in rows:
        key = (row["lot"].strip(), row["cell_id"].strip())
        attempt = int(row["attempt"])
        if not all(key) or attempt < 1 or attempt in cells[key]:
            raise ValueError(f"Invalid ID or duplicate/invalid attempt: {key}, {attempt}")
        cells[key][attempt] = classify(row)
    for key, attempts in cells.items():
        if 1 not in attempts:
            raise ValueError(f"Missing first attempt for {key}")
    if not cells:
        raise ValueError("No measurements found")
    return cells


def summarize(histories):
    first = Counter(history[1] for history in histories)
    latest = sum(history[max(history)] == "PASS" for history in histories)
    count = len(histories)
    return {
        "cells": count, "first_pass": first["PASS"],
        "first_yield": f'{first["PASS"] / count:.1%}',
        "latest_pass": latest, "latest_yield": f"{latest / count:.1%}",
        "retested_cells": sum(len(h) > 1 for h in histories),
        "first_ocv_only": first["OCV"], "first_acir_only": first["ACIR"],
        "first_both": first["OCV+ACIR"], "first_invalid": first["INVALID"]
    }


def save_csv(path, records):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def main():
    with (ROOT / "measurements.csv").open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    cells = group_cells(rows)
    lots = sorted({key[0] for key in cells})
    summary = []
    for lot in lots:
        histories = [h for (name, _), h in cells.items() if name == lot]
        summary.append({"lot": lot, **summarize(histories)})
    summary.append({"lot": "Overall", **summarize(list(cells.values()))})
    save_csv(ROOT / "summary.csv", summary)
    save_csv(ROOT / "results.csv", [dict(row, result=classify(row)) for row in rows])
    print("Lot        Cells    First pass    Latest pass")
    for row in summary:
        print(f'{row["lot"]:<10} {row["cells"]:>5} {row["first_yield"]:>13} {row["latest_yield"]:>14}')


if __name__ == "__main__":
    main()
