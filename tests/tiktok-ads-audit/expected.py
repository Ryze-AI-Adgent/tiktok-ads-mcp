#!/usr/bin/env python3
"""Recalculate the numbers of expected.md from the files in input/.

Standard library only. Run from any directory:

    python3 -I tests/tiktok-ads-audit/expected.py

Each line prints the value computed from the data, the value written in expected.md and OK or
MISMATCH. The exit code is 1 if any number does not match.

Rules (skills/tiktok-ads-audit/SKILL.md, rules of thumb): two equal 14-day windows; page-load friction =
at least 50 destination clicks per window, at least 30 baseline loads, load rate down 20% or more with
CTR within +/-20%; delivery mix = placement spend share up 15 points or more and its CPA at least 1.5 x
the other placement, at least 10 purchases each; attribution sensitivity = at least 10 purchases and
at least 50% from engaged-view or view credit; zero results: expected = spend / target CPA, under 1
nothing, 1 to under 3 review, 3 or more pause candidate; high cost: at least 10 purchases, CPA 1.5 x
target flag, 2 x target cut or rebuild; budget step: at most 10% of the smaller daily budget.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE / "input"
TARGET = 40.0           # target cost per purchase, given in prompt.md
CONTRIB = 0.62 - 0.17   # contribution margin before ads, from prompt.md
BASE = ("2026-10-26", "2026-11-08")
REC = ("2026-11-09", "2026-11-22")

results = []


def check(label, computed, expected):
    ok = computed == expected
    results.append(ok)
    print(f"{'OK      ' if ok else 'MISMATCH'}  {label}: computed {computed}, expected {expected}")


def read(name):
    with open(INPUT / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def f2(x):
    return f"{x:,.2f}"


def pct(x):
    return f"{x * 100:.1f}%"


def chg(new, old):
    return f"{(new / old - 1) * 100:+.1f}%"


rows = read("tiktok-adgroups-daily-28d.csv")
KEYS = ["Cost", "Impressions", "Clicks (destination)", "Landing page views", "Purchases",
        "Purchases (click-through)", "Purchases (engaged view-through)", "Purchases (view-through)", "Purchase value"]
agg = defaultdict(lambda: defaultdict(float))
budget, days_at_budget, days_rec = {}, defaultdict(int), defaultdict(int)
for r in rows:
    per = "base" if BASE[0] <= r["Date"] <= BASE[1] else "rec" if REC[0] <= r["Date"] <= REC[1] else None
    if per is None:
        continue
    g = r["Ad group name"]
    for k in KEYS:
        agg[(g, per)][k] += float(r[k])
    agg[(g, per)]["days"] += 1
    if per == "rec":
        budget[g] = float(r["Budget"])
        days_rec[g] += 1
        if float(r["Cost"]) >= 0.95 * float(r["Budget"]):
            days_at_budget[g] += 1

groups = sorted({g for g, _ in agg})

# totals
tb = sum(agg[(g, "base")]["Cost"] for g in groups)
tr = sum(agg[(g, "rec")]["Cost"] for g in groups)
check("total cost, baseline window", f2(tb), "7,000.00")
check("total cost, recent window", f2(tr), "7,370.00")
pb = sum(agg[(g, "base")]["Purchases"] for g in groups)
prc = sum(agg[(g, "rec")]["Purchases"] for g in groups)
check("purchases, baseline and recent", f"{pb:.0f} and {prc:.0f}", "169 and 140")
check("blended CPA, baseline to recent", f"{f2(tb / pb)} to {f2(tr / prc)}", "41.42 to 52.64")


def tot(per, k):
    return sum(agg[(g, per)][k] for g in groups)


check("impressions, baseline and recent", f"{tot('base', 'Impressions'):,.0f} and {tot('rec', 'Impressions'):,.0f}", "860,000 and 892,500")
cb, cr = tot("base", "Clicks (destination)"), tot("rec", "Clicks (destination)")
check("destination clicks and CTR", f"{cb:,.0f} ({cb / tot('base', 'Impressions') * 100:.2f}%) and {cr:,.0f} ({cr / tot('rec', 'Impressions') * 100:.2f}%)",
      "9,300 (1.08%) and 9,625 (1.08%)")
lb, lr = tot("base", "Landing page views"), tot("rec", "Landing page views")
check("landing page views and load rate", f"{lb:,.0f} ({lb / cb * 100:.1f}%) and {lr:,.0f} ({lr / cr * 100:.1f}%)", "7,880 (84.7%) and 6,904 (71.7%)")
split = lambda per: "/".join(f"{tot(per, k):.0f}" for k in ("Purchases (click-through)", "Purchases (engaged view-through)", "Purchases (view-through)"))
check("purchases click / engaged-view / view", f"{split('base')} and {split('rec')}", "119/28/22 and 90/29/21")
check("reported ROAS, baseline and recent", f"{tot('base', 'Purchase value') / tb:.2f} and {tot('rec', 'Purchase value') / tr:.2f}", "2.41 and 1.90")


def m(g, per):
    a = agg[(g, per)]
    return a


# 1. page-load friction: Broad - UGC
b, r = m("Broad - UGC", "base"), m("Broad - UGC", "rec")
ctr_b, ctr_r = b["Clicks (destination)"] / b["Impressions"], r["Clicks (destination)"] / r["Impressions"]
lr_b, lr_r = b["Landing page views"] / b["Clicks (destination)"], r["Landing page views"] / r["Clicks (destination)"]
check("Broad - UGC destination CTR", f"{pct(ctr_b)} to {pct(ctr_r)} ({chg(ctr_r, ctr_b)})", "1.0% to 1.0% (+0.0%)")
check("Broad - UGC load rate", f"{pct(lr_b)} to {pct(lr_r)} ({chg(lr_r, lr_b)})", "85.0% to 40.0% (-52.9%)")
check("Broad - UGC clicks and loads", f"{b['Clicks (destination)']:.0f}/{b['Landing page views']:.0f} to {r['Clicks (destination)']:.0f}/{r['Landing page views']:.0f}",
      "2800/2380 to 2750/1100")
check("Broad - UGC CPA", f"{f2(b['Cost'] / b['Purchases'])} to {f2(r['Cost'] / r['Purchases'])} ({r['Cost'] / r['Purchases'] / TARGET:.2f} x target)",
      "35.00 to 70.00 (1.75 x target)")

# 2. delivery mix: Interest - Skincare
pl = read("tiktok-adgroups-by-placement.csv")
P = defaultdict(lambda: defaultdict(float))
for x in pl:
    per = "base" if x["Start date"] == BASE[0] else "rec"
    P[(x["Ad group name"], per, x["Placement"])]["cost"] += float(x["Cost"])
    P[(x["Ad group name"], per, x["Placement"])]["p"] += float(x["Purchases"])


def share(g, per, plc):
    tot = sum(v["cost"] for (gg, pp, _), v in P.items() if gg == g and pp == per)
    return P[(g, per, plc)]["cost"] / tot


s_b, s_r = share("Interest - Skincare", "base", "Pangle"), share("Interest - Skincare", "rec", "Pangle")
check("Skincare Pangle spend share", f"{pct(s_b)} to {pct(s_r)} (+{(s_r - s_b) * 100:.1f} points)", "10.0% to 46.4% (+36.4 points)")
pg, tk = P[("Interest - Skincare", "rec", "Pangle")], P[("Interest - Skincare", "rec", "TikTok")]
check("Skincare recent CPA Pangle vs TikTok", f"{f2(pg['cost'] / pg['p'])} vs {f2(tk['cost'] / tk['p'])} = {pg['cost'] / pg['p'] / (tk['cost'] / tk['p']):.2f} x; purchases {pg['p']:.0f} and {tk['p']:.0f}",
      "65.00 vs 37.50 = 1.73 x; purchases 10 and 20")
check("Skincare Pangle recent spend (exposure)", f2(pg["cost"]), "650.00")
sb2, sr2 = share("Broad - Spark creators", "base", "Pangle"), share("Broad - Spark creators", "rec", "Pangle")
check("Spark creators Pangle share (no finding)", f"{pct(sb2)} to {pct(sr2)}", "8.0% to 9.0%")

# 3. attribution sensitivity: Broad - Spark creators
r = m("Broad - Spark creators", "rec")
view = r["Purchases (engaged view-through)"] + r["Purchases (view-through)"]
check("Spark creators view and engaged-view share", f"{view:.0f} of {r['Purchases']:.0f} = {pct(view / r['Purchases'])}", "24 of 40 = 60.0%")
check("Spark creators blended vs click-only CPA", f"{f2(r['Cost'] / r['Purchases'])} vs {f2(r['Cost'] / r['Purchases (click-through)'])}", "42.00 vs 105.00")

# 4. zero results
for g, exp in (("Lookalike - Purchasers 2%", "spend 280.00, expected 7.00, pause candidate"),
               ("Interest - Wellness test", "spend 90.00, expected 2.25, review")):
    r = m(g, "rec")
    e = r["Cost"] / TARGET
    lab = "nothing" if e < 1 else "review" if e < 3 else "pause candidate"
    check(f"{g} zero purchases", f"spend {f2(r['Cost'])}, expected {e:.2f}, {lab}" if r["Purchases"] == 0 else "has purchases", exp)
r = m("Lookalike - Purchasers 2%", "rec")
check("Lookalike load rate (tracking plausible)", pct(r["Landing page views"] / r["Clicks (destination)"]), "84.5%")

# 5. high cost
r = m("Interest - Beauty lovers", "rec")
check("Beauty lovers CPA", f"{f2(r['Cost'] / r['Purchases'])} on {r['Purchases']:.0f} purchases = {r['Cost'] / r['Purchases'] / TARGET:.2f} x target",
      "93.33 on 12 purchases = 2.33 x target")
b = m("Interest - Beauty lovers", "base")
check("Beauty lovers baseline CPA", f"{f2(b['Cost'] / b['Purchases'])} ({b['Cost'] / b['Purchases'] / TARGET:.2f} x target)", "74.67 (1.87 x target)")
check("Beauty lovers click-to-purchase rate (no post-click finding)",
      f"{pct(b['Purchases (click-through)'] / b['Clicks (destination)'])} to {pct(r['Purchases (click-through)'] / r['Clicks (destination)'])}",
      "0.9% to 0.8%")
for g in ("Interest - Skincare", "Site visitors 30d"):
    r = m(g, "rec")
    print(f"info  {g} recent CPA {f2(r['Cost'] / r['Purchases'])}")
r = m("Site visitors 30d", "rec")
check("Site visitors 30d CPA vs target", f"{f2(r['Cost'] / r['Purchases'])} = {r['Cost'] / r['Purchases'] / TARGET:.3f} x target on {r['Purchases']:.0f}",
      "25.00 = 0.625 x target on 28")
check("Site visitors 30d days at budget (cost >= 95% of budget)", f"{days_at_budget['Site visitors 30d']} of {days_rec['Site visitors 30d']}", "14 of 14")
check("Beauty lovers days at budget", f"{days_at_budget['Interest - Beauty lovers']} of {days_rec['Interest - Beauty lovers']}", "14 of 14")
check("daily budgets: Beauty lovers and Site visitors 30d", f"{budget['Interest - Beauty lovers']:.2f} and {budget['Site visitors 30d']:.2f}", "80.00 and 50.00")
check("Wellness test: spend at which 3 purchases are expected", f2(3 * TARGET), "120.00")
step = 0.10 * min(budget["Interest - Beauty lovers"], budget["Site visitors 30d"])
check("first transfer step", f"{step:.2f} a day", "5.00 a day")

# 6. ROAS and break-even
be = 1 / CONTRIB
check("break-even ROAS", f"{be:.2f}", "2.22")
for g, exp in (("Interest - Beauty lovers", "1.07, after ads -580.00"), ("Broad - UGC", "1.43, after ads -750.00"),
               ("Site visitors 30d", "4.00, after ads 560.00")):
    r = m(g, "rec")
    check(f"{g} reported ROAS and contribution after ads", f"{r['Purchase value'] / r['Cost']:.2f}, after ads {r['Purchase value'] * CONTRIB - r['Cost']:.2f}", exp)

# 7. post-click check on Skincare (load holds, click-to-purchase change below 25%)
b, r = m("Interest - Skincare", "base"), m("Interest - Skincare", "rec")
check("Skincare load rate and click-to-purchase", f"{pct(b['Landing page views'] / b['Clicks (destination)'])} to {pct(r['Landing page views'] / r['Clicks (destination)'])}; "
      f"{chg(r['Purchases (click-through)'] / r['Clicks (destination)'], b['Purchases (click-through)'] / b['Clicks (destination)'])}",
      "84.0% to 83.0%; -5.8%")

# action total
act = m("Broad - UGC", "rec")["Cost"] + m("Interest - Beauty lovers", "rec")["Cost"] + pg["cost"] + m("Lookalike - Purchasers 2%", "rec")["Cost"]
check("observed spend on rows with actions (4 rows)", f2(act), "4,150.00")
outside = m("Broad - Spark creators", "rec")["Cost"] + m("Interest - Wellness test", "rec")["Cost"]
check("kept outside the action total (attribution check + review)", f2(outside), "1,770.00")

print()
print(f"{sum(results)} of {len(results)} numbers match")
sys.exit(0 if all(results) else 1)
