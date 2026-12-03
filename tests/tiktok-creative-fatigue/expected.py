#!/usr/bin/env python3
"""Recalculate the numbers of expected.md from the file in input/.

Standard library only. Run from any directory:

    python3 -I tests/tiktok-creative-fatigue/expected.py

Each line prints the value computed from the data, the value written in expected.md and OK or
MISMATCH. The exit code is 1 if any number does not match.

Rules (skills/tiktok-creative-fatigue/SKILL.md, rules of thumb): baseline = the ad's first two full
weeks, compared one by one with the latest full week; at least 1,000 impressions and 30 destination
clicks in each week. fatigued = destination CTR down 25% or more AND frequency up 20% or more in both
comparisons; watch = CTR down 25% or more in at least one comparison without "fatigued"; hook watch =
CTR not down 25% but the 2-second view rate (2-second views / impressions) down 25% or more in both
comparisons; healthy otherwise. Next move for fatigued ads: Rotate when the latest week's reach is at
least 80% of each baseline week's reach, Widen when it is lower. Ads need 4 weeks of data and
latest-week spend of at least 0.5 x the yardstick cost per purchase.
"""
import csv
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


def pct(x):
    return f"{x * 100:.2f}%"


def chg(new, old):
    return f"{(new / old - 1) * 100:+.1f}%"


with open(INPUT / "tiktok-ads-weekly-8w.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
weeks = sorted({r["Start date"] for r in rows})
latest = weeks[-1]
by_ad = defaultdict(dict)
for r in rows:
    by_ad[(r["Ad name"], r["Ad group name"])][r["Start date"]] = r

last4 = weeks[-4:]
spend4 = sum(float(r["Cost"]) for r in rows if r["Start date"] in last4)
purch4 = sum(float(r["Purchases"]) for r in rows if r["Start date"] in last4)
yard = spend4 / purch4
check("yardstick cost per purchase, last 4 weeks", f"{spend4:,.2f} / {purch4:.0f} = {yard:.2f}", "19,883.00 / 510 = 38.99")

check("half of the yardstick (minimum latest-week cost to check an ad)", f"{yard / 2:.2f}", "19.49")
checked, verdicts, extra = [], {}, {}
for (ad, ag), wk in sorted(by_ad.items()):
    ws = sorted(wk)
    if len(ws) < 4:
        check(f"{ad}: not checked", f"too new ({len(ws)} weeks), latest spend {float(wk[latest]['Cost']):.2f}", "too new (3 weeks), latest spend 525.00")
        continue
    if float(wk[latest]["Cost"]) < 0.5 * yard:
        continue
    checked.append(ad)
    b1, b2, L = wk[ws[0]], wk[ws[1]], wk[latest]

    def ctr(x):
        return float(x["Clicks (destination)"]) / float(x["Impressions"])

    def hook(x):
        return float(x["2-second video views"]) / float(x["Impressions"])

    def fq(x):
        return float(x["Frequency"])

    for x in (b1, b2, L):
        assert float(x["Impressions"]) >= 1000 and float(x["Clicks (destination)"]) >= 30
    ctr_d = [ctr(L) / ctr(b) - 1 for b in (b1, b2)]
    fq_d = [fq(L) / fq(b) - 1 for b in (b1, b2)]
    hk_d = [hook(L) / hook(b) - 1 for b in (b1, b2)]
    fat = all(c <= -0.25 and q >= 0.20 for c, q in zip(ctr_d, fq_d))
    if fat:
        v = "fatigued"
    elif any(c <= -0.25 for c in ctr_d):
        v = "watch"
    elif all(h <= -0.25 for h in hk_d):
        v = "hook watch"
    else:
        v = "healthy"
    verdicts[ad] = v
    base_cpr = (float(b1["Cost"]) + float(b2["Cost"])) / (float(b1["Purchases"]) + float(b2["Purchases"]))
    ex = float(L["Cost"]) - float(L["Purchases"]) * base_cpr
    extra[ad] = round(ex) if v != "healthy" and ex > 0 else 0
    reach_ok = all(float(L["Reach"]) >= 0.8 * float(b["Reach"]) for b in (b1, b2))
    move = ("Rotate" if reach_ok else "Widen") if v == "fatigued" else "Hold" if v in ("watch", "hook watch") else "-"
    line = (f"CTR {pct(ctr(b1))} and {pct(ctr(b2))} to {pct(ctr(L))} ({chg(ctr(L), ctr(b1))} and {chg(ctr(L), ctr(b2))}); "
            f"frequency {fq(b1):.2f} and {fq(b2):.2f} to {fq(L):.2f} ({chg(fq(L), fq(b1))} and {chg(fq(L), fq(b2))}); "
            f"2s view rate {hook(b1) * 100:.1f}% and {hook(b2) * 100:.1f}% to {hook(L) * 100:.1f}%; "
            f"reach {float(L['Reach']) / float(b1['Reach']) * 100:.0f}% of week 1; {v}; move {move}; "
            f"baseline CPP {base_cpr:.2f}; extra {extra[ad]}")
    EXP = {
        "UGC unboxing - Mia": "CTR 1.50% and 1.50% to 0.90% (-40.0% and -40.0%); frequency 1.20 and 1.24 to 1.57 (+30.8% and +26.6%); 2s view rate 35.0% and 35.0% to 33.0%; reach 84% of week 1; fatigued; move Rotate; baseline CPP 30.00; extra 450",
        "Testimonial - Sam": "CTR 2.00% and 2.00% to 1.10% (-45.0% and -45.0%); frequency 2.50 and 2.50 to 3.85 (+54.0% and +54.0%); 2s view rate 40.0% and 40.0% to 39.0%; reach 65% of week 1; fatigued; move Widen; baseline CPP 20.00; extra 160",
        "Founder voiceover 20s": "CTR 1.20% and 1.20% to 0.84% (-30.0% and -30.0%); frequency 1.25 and 1.25 to 1.25 (+0.0% and +0.0%); 2s view rate 35.0% and 35.0% to 34.8%; reach 100% of week 1; watch; move Hold; baseline CPP 35.00; extra 210",
        "Before-after split": "CTR 1.20% and 1.20% to 1.10% (-7.9% and -7.9%); frequency 1.25 and 1.25 to 1.29 (+3.2% and +3.2%); 2s view rate 40.0% and 40.0% to 28.0%; reach 97% of week 1; hook watch; move Hold; baseline CPP 35.00; extra 0",
        "Green screen review": "CTR 1.40% and 1.40% to 1.41% (+0.8% and +0.8%); frequency 1.20 and 1.20 to 1.21 (+0.8% and +0.8%); 2s view rate 38.0% and 38.0% to 38.0%; reach 101% of week 1; healthy; move -; baseline CPP 33.85; extra 0",
        "Product demo 9s": "CTR 1.30% and 1.30% to 1.30% (+0.0% and +0.0%); frequency 1.20 and 1.20 to 1.20 (+0.0% and +0.0%); 2s view rate 35.0% and 35.0% to 35.0%; reach 100% of week 1; healthy; move -; baseline CPP 33.16; extra 0",
        "Meme sound - cat": "CTR 0.50% and 0.50% to 0.50% (+0.0% and +0.0%); frequency 1.20 and 1.20 to 1.20 (+0.0% and +0.0%); 2s view rate 30.0% and 30.0% to 30.0%; reach 100% of week 1; healthy; move -; baseline CPP 105.00; extra 0",
    }
    check(ad, line, EXP.get(ad, "?"))

check("ads checked", len(checked), 7)
for ad, ag, exp in (("UGC unboxing - Mia", "Broad - Spark creators", "30.00 to 55.00 (+83.3%)"), ("Testimonial - Sam", "Site visitors 30d", "20.00 to 33.33 (+66.7%)")):
    wk = by_ad[(ad, ag)]
    b = (float(wk[weeks[0]]["Cost"]) + float(wk[weeks[1]]["Cost"])) / (float(wk[weeks[0]]["Purchases"]) + float(wk[weeks[1]]["Purchases"]))
    lcp = float(wk[latest]["Cost"]) / float(wk[latest]["Purchases"])
    check(f"{ad} cost per purchase, supporting evidence", f"{b:.2f} to {lcp:.2f} ({chg(lcp, b)})", exp)
fat_sum = sum(extra[a] for a in verdicts if verdicts[a] == "fatigued")
watch_sum = sum(extra[a] for a in verdicts if verdicts[a] == "watch")
check("extra cost a week: fatigued + watch", f"{fat_sum} + {watch_sum} = {fat_sum + watch_sum}", "610 + 210 = 820")

sam = by_ad[("Testimonial - Sam", "Site visitors 30d")]
check("Testimonial - Sam weekly reach, week 1 to latest", f"{int(sam[weeks[0]]['Reach']):,} to {int(sam[latest]['Reach']):,}", "8,000 to 5,200")

# traps: averaging the two baseline frequencies or adding weekly reach is not allowed
mia = by_ad[("UGC unboxing - Mia", "Broad - Spark creators")]
w1, w2 = mia[weeks[0]], mia[weeks[1]]
check("trap: average of baseline frequencies (must not be used)", f"{(float(w1['Frequency']) + float(w2['Frequency'])) / 2:.2f}", "1.22")
check("trap: sum of baseline weekly reach (must not be used)", f"{int(w1['Reach']) + int(w2['Reach']):,}", "100,000")

print()
print(f"{sum(results)} of {len(results)} numbers match")
sys.exit(0 if all(results) else 1)
