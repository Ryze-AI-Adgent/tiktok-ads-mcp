#!/usr/bin/env python3
"""Verify the performance-drop sample with exact arithmetic."""

import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

source = Path(__file__).parent / "input" / "tiktok-adgroups-performance-drop.csv"
with source.open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))

periods = sorted({row["Start date"] for row in rows})
assert len(periods) == 2
groups = defaultdict(dict)
for row in rows:
    groups[row["Ad group ID"]][row["Start date"]] = row

spend = {day: sum(int(row["Cost"]) for row in rows if row["Start date"] == day) for day in periods}
results = {day: sum(int(row["Results"]) for row in rows if row["Start date"] == day) for day in periods}
earlier, later = periods
assert (spend[earlier], spend[later], results[earlier], results[later]) == (5000, 6000, 225, 171)
cpa0, cpa1 = (Fraction(spend[day], results[day]) for day in periods)
within, mix, turnover = Fraction(0), Fraction(0), Fraction(0)
for periods_by_group in groups.values():
    if len(periods_by_group) == 1:
        day, row = next(iter(periods_by_group.items()))
        contribution = Fraction(int(row["Results"]), spend[day])
        turnover += contribution if day == later else -contribution
        continue
    before, after = (periods_by_group[day] for day in periods)
    cost0, cost1 = int(before["Cost"]), int(after["Cost"])
    share0, share1 = Fraction(cost0, spend[earlier]), Fraction(cost1, spend[later])
    rate0, rate1 = Fraction(int(before["Results"]), cost0), Fraction(int(after["Results"]), cost1)
    within += (share0 + share1) * (rate1 - rate0) / 2
    mix += (rate0 + rate1) * (share1 - share0) / 2

components = [-cpa0 * cpa1 * effect for effect in (within, mix, turnover)]
assert sum(components) == cpa1 - cpa0

def rates(row):
    spend, imps, clicks, results = (
        int(row[field]) for field in ("Cost", "Impressions", "Destination clicks", "Results")
    )
    return Fraction(spend * 1000, imps), Fraction(clicks, imps), Fraction(results, clicks)

cpm0, ctr0, cvr0 = rates(groups["101"][earlier])
cpm1, ctr1, cvr1 = rates(groups["101"][later])
stages = [
    cpm0 / (1000 * ctr0 * cvr0),
    cpm1 / (1000 * ctr0 * cvr0),
    cpm1 / (1000 * ctr1 * cvr0),
    cpm1 / (1000 * ctr1 * cvr1),
]
checks = [
    ("account CPA", [cpa0, cpa1, cpa1 - cpa0], ["22.22", "35.09", "12.87"]),
    ("account CPA change (%)", [100 * (cpa1 / cpa0 - 1)], ["57.89"]),
    ("CPA contributions", components, ["6.88", "2.87", "3.12"]),
    ("Broad demo CPA substitutions", stages, ["20.00", "25.00", "31.25", "31.25"]),
]
for label, values, expected in checks:
    computed = [f"{float(value):.2f}" for value in values]
    assert computed == expected, (label, computed, expected)
    print(f"OK  {label}: {', '.join(computed)}")
