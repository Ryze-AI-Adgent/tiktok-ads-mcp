#!/usr/bin/env python3
"""Recalculate the numbers of expected.md from the files in input/.

Standard library only. Run from any directory:

    python3 -I tests/tiktok-pixel-events-api-check/expected.py

Each line prints the value computed from the data, the value written in expected.md and OK or
MISMATCH. The exit code is 1 if any number does not match.

Rules (skills/tiktok-pixel-events-api-check/SKILL.md, rules of thumb): R = platform purchases / real
orders. TikTok above 1.00 alone is a strong over-count sign. Spike = R above 1.5 x the baseline R
(median daily R of the first 14 days) for 2 or more 3-day windows in a row; change date = first
single day above the line, trigger date = the day the second window in a row is above it. Duplicate
Pixel + Events API = both sources present and (browser + server purchase events) / real orders at 1.3
or more. Lost tagging = GA4 purchases from the TikTok source at 0 for 2 or more days in a row while
TikTok reports at least 3 click-through purchases and spend that day. Values: platform average value /
real average order value outside 0.8 to 1.2.
"""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE / "input"
results = []


def check(label, computed, expected):
    ok = computed == expected
    results.append(ok)
    print(f"{'OK      ' if ok else 'MISMATCH'}  {label}: computed {computed}, expected {expected}")


def read(name):
    with open(INPUT / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


orders = {r["Date"]: int(r["Orders"]) for r in read("shop-orders-daily.csv")}
sales = {r["Date"]: float(r["Net sales"]) for r in read("shop-orders-daily.csv")}
tt = {r["Date"]: r for r in read("tiktok-purchases-daily.csv")}
em = {r["Date"]: r for r in read("tiktok-events-manager-purchase.csv")}
ga = defaultdict(dict)
for r in read("ga4-purchases-by-source.csv"):
    ga[r["Date"]][r["Session source / medium"]] = int(r["Purchases"])
D = sorted(orders)
check("period and real orders", f"{D[0]} to {D[-1]}, {len(D)} days, {sum(orders.values())} orders", "2026-10-24 to 2026-11-22, 30 days, 1401 orders")

P = {d: int(tt[d]["Purchases"]) for d in D}
C = {d: int(tt[d]["Purchases (click-through)"]) for d in D}
tot_p = sum(P.values())
check("TikTok purchases and R, whole period", f"{tot_p}, R {tot_p / sum(orders.values()):.2f}", "942, R 0.67")
ga_tot = sum(sum(v.values()) for v in ga.values())
check("GA4 purchases and R, whole period", f"{ga_tot}, R {ga_tot / sum(orders.values()):.2f}", "1264, R 0.90")

base_days = D[:14]
base_r = statistics.median(P[d] / orders[d] for d in base_days)
check("baseline R (median daily R, first 14 days)", f"{base_r:.3f}", "0.402")
line = 1.5 * base_r
change = next(d for d in D if P[d] / orders[d] > line)
check("change date (first day above 1.5 x baseline)", change, "2026-11-10")
run, trigger = 0, None
for i in range(2, len(D)):
    w = D[i - 2:i + 1]
    r3 = sum(P[d] for d in w) / sum(orders[d] for d in w)
    run = run + 1 if r3 > line else 0
    if run == 2 and trigger is None:
        trigger = D[i]
check("trigger date (2nd 3-day window above the line)", trigger, "2026-11-12")
w3 = {D[i]: sum(P[d] for d in D[i - 2:i + 1]) / sum(orders[d] for d in D[i - 2:i + 1]) for i in range(2, len(D))}
check("3-day R ending 2026-11-10, 11-11, 11-12 against the line", f"{w3['2026-11-10']:.3f}, {w3['2026-11-11']:.3f}, {w3['2026-11-12']:.3f} vs {line:.3f}", "0.593, 0.817, 1.038 vs 0.603")
pre = [d for d in D if d < "2026-11-10"]
post = [d for d in D if d >= "2026-11-10"]
rp = sum(P[d] for d in pre) / sum(orders[d] for d in pre)
rq = sum(P[d] for d in post) / sum(orders[d] for d in post)
check("TikTok purchases vs orders before 2026-11-10", f"{sum(P[d] for d in pre)} vs {sum(orders[d] for d in pre)}", "319 vs 796")
check("R before and from 2026-11-10", f"{rp:.2f} and {rq:.2f}", "0.40 and 1.03")
check("TikTok purchases vs orders from 2026-11-10", f"{sum(P[d] for d in post)} vs {sum(orders[d] for d in post)}", "623 vs 605")

br = sum(int(em[d]["Browser events (Pixel)"]) for d in post)
sv = sum(int(em[d]["Server events (Events API)"]) for d in post)
check("Events Manager from 2026-11-10: browser + server per real order", f"{br} + {sv} = {br + sv}, {(br + sv) / sum(orders[d] for d in post):.2f} per order", "375 + 590 = 965, 1.60 per order")
check("server events before 2026-11-10", sum(int(em[d]["Server events (Events API)"]) for d in pre), 0)

zero = [d for d in D if ga[d].get("tiktok / cpc", 0) == 0]
check("GA4 tiktok / cpc at zero", f"{zero[0]} to {zero[-1]} ({len(zero)} days)", "2026-11-17 to 2026-11-22 (6 days)")
check("TikTok click-through purchases on those days (min, sum)", f"{min(C[d] for d in zero)}, {sum(C[d] for d in zero)}", "24, 159")
check("TikTok spend on those days", f"{sum(float(tt[d]['Cost']) for d in zero):,.2f}", "1,836.00")
pre_ga = sum(ga[d].get("tiktok / cpc", 0) for d in pre)
pre_c = sum(C[d] for d in pre)
check("before the changes: GA4 tiktok / cpc vs TikTok click-through", f"{pre_ga} vs {pre_c} = {pre_ga / pre_c:.2f}", "112 vs 175 = 0.64")
dir_b = statistics.mean(ga[d]["(direct) / (none)"] for d in D if d < "2026-11-17")
dir_a = statistics.mean(ga[d]["(direct) / (none)"] for d in zero)
check("GA4 (direct) / (none) per day before and after 2026-11-17", f"{dir_b:.1f} to {dir_a:.1f}", "9.3 to 15.7")

view = sum(int(tt[d]["Purchases (engaged view-through)"]) + int(tt[d]["Purchases (view-through)"]) for d in D)
check("TikTok purchases from engaged-view or view credit", f"{view} of {tot_p} = {view / tot_p * 100:.1f}%", "423 of 942 = 44.9%")

val = sum(float(tt[d]["Purchase value"]) for d in D) / tot_p
aov = sum(sales.values()) / sum(orders.values())
check("values: TikTok average value / real average order", f"{val:.2f} / {aov:.2f} = {val / aov:.2f}", "73.16 / 72.11 = 1.01")

camp = read("tiktok-campaign-spend.csv")
stake = sum(float(r["Cost"]) for r in camp if r["Start date"] == "2026-11-10" and r["Optimization goal"] == "Purchase")
check("spend bidding on the doubled purchase signal, 2026-11-10 to 2026-11-22", f"{stake:,.2f}", "3,460.86")
aw = sum(float(r["Cost"]) for r in camp if r["Start date"] == "2026-11-10" and r["Optimization goal"] != "Purchase")
check("awareness spend in that window (not affected)", f"{aw:,.2f}", "517.14")

print()
print(f"{sum(results)} of {len(results)} numbers match")
sys.exit(0 if all(results) else 1)
