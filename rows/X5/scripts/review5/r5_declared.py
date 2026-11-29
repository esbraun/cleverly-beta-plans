"""Per consistent cell of the IPSI and static families: declared rows left after the collapse rule
of plan 5.1 (own/eff < 0.5 read), the largest declared |mean| and its b_u = |mean| + 2.5758/sqrt(R_p),
and whether any cell is left with no declared row.  Also: the family pass at R = 2,000 when the
collapse threshold is moved, the smallest R reaching 0.95 at each threshold, and the family R with
no collapse rule and only the plan's b_u >= 0.25 rule (every row whose b_u reaches 0.25 read).
Everything is family5.py's reading (predictive rows, failure leg at a share of 0.003) on the
engine-solver pilots own6_S_ipsi.txt and own6_S0_ipsi.txt.
Usage (from this folder): r5_declared.py"""
import os, sys, math, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np
sys.argv = ["family5.py", "own6_S_ipsi.txt", "own6_S0_ipsi.txt"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import family5 as f5
rows = f5.rows
cells = {}
for law, c, k, b, oe in rows:
    cells.setdefault((law, c), []).append((k, b, oe))
print("IPSI cells with a collapsed row (R_p = 1,000, b_u half-width 0.081):")
for key, v in sorted(cells.items()):
    decl = [(k, b) for k, b, oe in v if oe >= 0.5]
    if len(decl) < len(v):
        worst = max(decl, key=lambda x: abs(x[1]))
        print(f"  {key[0]} {key[1]:7s}: {len(decl)} of {len(v)} rows declared ({', '.join(k for k, _ in decl)}); "
              f"largest declared {worst[0]} {worst[1]:+.3f}, b_u {abs(worst[1]) + 2.5758 / math.sqrt(1000):.3f}")
print("cells with no declared row:", [k for k, v in cells.items() if all(oe < 0.5 for _, _, oe in v)])
for thr in (0.4, 0.5, 0.6):
    decl = [r for r in rows if r[4] >= thr]
    print(f"collapse threshold {thr}: {len(decl)} declared rows, family P at R=2000 {f5.fam(decl, 2000, f5.SHARE):.4f}")
print("smallest R (multiple of 400, >= 2,000) with family P >= 0.95, by collapse threshold:")
for thr in (0.3, 0.35, 0.4, 0.45, 0.5):
    decl = [r for r in rows if r[4] >= thr]
    R = next((R for R in range(2000, 20001, 400) if f5.fam(decl, R, f5.SHARE) >= 0.95), None)
    moved = sorted((r[0], r[1], r[2], r[3], r[4]) for r in rows if 0.3 <= r[4] < thr)
    print(f"  {thr}: R = {R}; P there {f5.fam(decl, R, f5.SHARE) if R else float('nan'):.4f}")
print("rows with own/eff in [0.40, 0.55):", [(r[0], r[1], r[2], r[3], r[4]) for r in rows if 0.40 <= r[4] < 0.55])
bu = lambda r: abs(r[3]) + 2.5758 / math.sqrt(1000)
only_bu = [r for r in rows if bu(r) < 0.25]
print(f"no collapse rule, only the b_u >= 0.25 rule: {len(only_bu)} declared rows (read: "
      f"{[(r[0], r[1], r[2], r[3]) for r in rows if bu(r) >= 0.25]})")
for R in (2000, 2400, 2800, 3200, 3600, 4000, 4400, 4800):
    print(f"  R={R}: family P {f5.fam(only_bu, R, f5.SHARE):.4f} (no failures {f5.fam(only_bu, R, 0):.4f})")
