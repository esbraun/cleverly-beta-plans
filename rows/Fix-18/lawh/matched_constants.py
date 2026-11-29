"""The matched-law constants of law H's sizing rule (lawh-study.md, "Sizing").

Run from cleverly-tmle (PYTHONPATH=.) on branch claude/fix18-lawh:
    python /home/user/cleverly-beta-plans/rows/Fix-18/lawh/matched_constants.py
Reads the Stage 2/3/4 draws (scale at 2) and prints, with the law H reader's own statistics:
the X-minus-O gaps and paired bootstrap SDs at R = 400 (X = 4b/4a, O = 4g/4e; H4-like 4c against
Stage 1b), reading 5's distance form, and the H1-minus-O bootstrap SD of a 50-pair pilot, averaged over
the 8 disjoint 50-draw blocks, at each size."""
import json
from pathlib import Path

import numpy as np

from tests.studies import mtp_ratio_second_order_read as rd

B = Path(__file__).resolve().parent.parent
KEYS = ("estimate", "se", "truth", "curve_var", "pn_d0", "var_d0")


def load(f):
    out = {}
    for line in open(B / f):
        r = json.loads(line)
        c = r["contrasts"]["scale at 2"] if "contrasts" in r else r
        out[r["replicate"]] = {k: c[k] for k in KEYS}
    return out


def fields(d, reps):
    x = {k: np.array([d[r][k] for r in reps], dtype=float) for k in KEYS}
    x["ratio_max"] = x["ratio_ess"] = np.zeros(len(reps))
    return x


def diff(key, n):
    return lambda a, b: rd.stats_of(a, n)[key] - rd.stats_of(b, n)[key]


out = {}
for n, h1f, xf, of in ((2000, "stage12/stage2.jsonl", "stage4/4b.jsonl", "stage4/4g.jsonl"),
                       (8000, "stage12/stage3.jsonl", "stage4/4a.jsonl", "stage4/4e.jsonl")):
    h1, x, o = load(h1f), load(xf), load(of)
    reps = sorted(set(h1) & set(x) & set(o))
    g1, g2, g3 = (fields(d, reps) for d in (h1, x, o))
    s1, s2, s3 = (rd.stats_of(g, n) for g in (g1, g2, g3))
    for key in ("net", "curve", "efficiency"):
        out[f"gap {key} {n}"] = s2[key] - s3[key]
        out[f"sd {key} {n}"] = float(np.nanstd(rd.bootstrap([g2, g3], diff(key, n), 21), ddof=1))
    def five(a, b, c):
        h1, x, o = (rd.stats_of(g, n)["net"] for g in (a, b, c))
        return abs(x - o) - abs(h1 - o)

    boot = rd.bootstrap([g1, g2, g3], five, 23)
    out[f"gap five {n}"] = five(g1, g2, g3)
    out[f"sd five {n}"] = float(np.nanstd(boot, ddof=1))
    out[f"bootstrap P five {n}"] = float(np.mean(boot <= rd.COMPARATIVE_MARGIN))
    # The pilot analogue: the H1-minus-O bootstrap SD on each of the 8 disjoint 50-draw blocks,
    # averaged (one block alone varies by 15 to 20%, design review round 2, B1).
    for key in ("net", "curve", "efficiency"):
        blocks = []
        for start in range(0, 400, 50):
            block = [r for r in reps if start <= r < start + 50]
            p1, p3 = fields(h1, block), fields(o, block)
            blocks.append(float(np.nanstd(rd.bootstrap([p1, p3], diff(key, n), 31 + start), ddof=1)))
        out[f"pilot sd {key} {n}"] = float(np.mean(blocks))
c, b = load("stage4/4c.jsonl"), load("stage12/stage1b.jsonl")
reps = sorted(set(c) & set(b))
gc, gb = fields(c, reps), fields(b, reps)
out["gap net H4"] = rd.stats_of(gc, 2000)["net"] - rd.stats_of(gb, 2000)["net"]
out["sd net H4"] = float(np.nanstd(rd.bootstrap([gc, gb], diff("net", 2000), 24), ddof=1))
for k, v in out.items():
    print(f"{k:24s} {v:+.5f}")

# The remedy inflation (lawh-study.md, "Remedy pilot"; design review round 6, S1): on each size's
# X-minus-O pair, each of the 8 disjoint 50-draw blocks' bootstrap SD times sqrt(50 / 400) over
# the 400-draw SD. The reader's REMEDY_INFLATION is, per statistic and size, the larger of 1 over
# the 20th percentile of all 48 ratios and 1 over that of the cell's 8.
ratios_all = []
for n, xf, of in ((2000, "stage4/4b.jsonl", "stage4/4g.jsonl"), (8000, "stage4/4a.jsonl", "stage4/4e.jsonl")):
    x, o = load(xf), load(of)
    reps = sorted(set(x) & set(o))
    gx, go = fields(x, reps), fields(o, reps)
    for key in ("net", "curve", "efficiency"):
        full = float(np.nanstd(rd.bootstrap([gx, go], diff(key, n), 21), ddof=1))
        cell = []
        for start in range(0, 400, 50):
            block = [r for r in reps if start <= r < start + 50]
            sd = float(np.nanstd(rd.bootstrap([fields(x, block), fields(o, block)], diff(key, n), 41 + start), ddof=1))
            cell.append(sd * np.sqrt(50 / 400) / full)
        ratios_all += cell
        print(f"remedy inflation {key} {n}: cell 1/q20 {1 / np.quantile(cell, 0.2):.3f}, block mean {np.mean(cell):.3f}")
print(f"remedy inflation pooled 1/q20 {1 / np.quantile(ratios_all, 0.2):.3f}")

# H4-H5's own analogue (design review round 6, verification V1): 4c against 1b at 2,000. Its net
# and efficiency factors (no 8,000 analogue exists) set H4-H5's at both sizes, where larger.
gc, gb = fields(c, reps), fields(b, reps)
for key in ("net", "efficiency"):
    full = float(np.nanstd(rd.bootstrap([gc, gb], diff(key, 2000), 21), ddof=1))
    cell = []
    for start in range(0, 400, 50):
        block = [r for r in reps if start <= r < start + 50]
        sd = float(np.nanstd(rd.bootstrap([fields(c, block), fields(b, block)], diff(key, 2000), 41 + start), ddof=1))
        cell.append(sd * np.sqrt(50 / 400) / full)
    print(f"remedy inflation H45 {key}: cell 1/q20 {1 / np.quantile(cell, 0.2):.3f}, block mean {np.mean(cell):.3f}")
