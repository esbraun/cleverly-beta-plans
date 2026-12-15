"""Fill the rev 3 placeholders of plan-part4.md and remed2.md from callq3.out and memq3.out."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

P4 = Path(__file__).resolve().parents[1]
P3 = P4 / "proto3"


def summaries(path):
    out = {}
    for line in (P3 / path).read_text().splitlines():
        if line.startswith("SUMMARY "):
            d = json.loads(line[8:])
            out.setdefault((d["pickle"].removesuffix(".pkl"), d["threads"]), d)
    return out


def first_call(path):
    """The measured call of each memq cell (its JSON line)."""
    out, name = {}, None
    for line in (P3 / path).read_text().splitlines():
        if line.startswith("== "):
            name = line.split()[1]
        elif line.startswith("{") and name and name not in out:
            out[name] = json.loads(line)
    return out


call = summaries("callq3.out")
mem = summaries("memq3.out")
mcall = first_call("memq3.out")


def t(pk, th="1"):
    return call[(pk, th)]["warm_median_s"]


def warm(pk):
    return ", ".join(f"{x:g}" for x in call[(pk, "1")]["warm_s"])


def cop(pk):
    m = mem[(pk, "1")]
    return m["peak_copies"], m["peak_max_MB"], round(m["hwm_max_MB"] / m["design_MB"], 2)


A1, A2, A4P, P20 = ("n100000_p100_f10_k2_nc", "n100000_p100_f10_k3_nc",
                    "n100000_p300_f10_k2_nc", "n100000_p20_f10_k2_nc")
N10, N30, N300, CL = ("n10000_p100_f10_k2_nc", "n30000_p100_f10_k2_nc",
                      "n300000_p100_f10_k2_nc", "n100000_p100_f10_k2_nc_cl2000")
L300, L100 = "n100000_p300_f10_k2_lbfgs", "n100000_p100_f10_k2_lbfgs"

ns = np.array([1e4, 3e4, 1e5, 3e5])
nt = np.array([t(N10), t(N30), t(A1), t(N300)])
n_exp = np.polyfit(np.log(ns), np.log(nt), 1)[0]
peaks = np.array([mem[(k, "1")]["peak_max_MB"] for k in (N10, N30, A1, N300)])
slope, icpt = np.polyfit(ns, peaks, 1)
at1m = icpt + slope * 1e6
ps, ds = np.array([20, 100, 300]), np.array([72, 356, 1052])
pt = np.array([t(P20), t(A1), t(A4P)])
p_exp = np.polyfit(np.log(ps), np.log(pt), 1)[0]
d_exp = np.polyfit(np.log(ds), np.log(pt), 1)[0]
loc1 = math.log(pt[1] / pt[0]) / math.log(5)
loc2 = math.log(pt[2] / pt[1]) / math.log(3)
FIT = 144.5
a4 = t(A4P)
ratio, over = a4 / FIT, a4 / 72.2
a2_margin = 65.0 - t(A2)
d1, d2, d4 = t(A1, None), t(A2, None), t(A4P, None)

c = {k: cop(k) for k in (A1, A2, A4P, P20, N10, N30, N300, CL, L300, L100)}
print("n_exp", n_exp, "1M", at1m, slope * 1e3 / 1e6, icpt, "p_exp", p_exp, d_exp, loc1, loc2,
      "ratio", ratio, over, a2_margin, file=sys.stderr)
for k, v in c.items():
    print(k, v, mcall[k]["refusal"], mcall[k]["nu2_correction"], file=sys.stderr)


def f1(x):
    return f"{x:.1f}"


def row(cell, size, k, pk, line, default=""):
    cp, mb, hwm = c[pk]
    return (f"| {cell} | {size} | {k} | {f1(t(pk)) if t(pk) >= 10 else f'{t(pk):.2f}'}"
            f"{f' ({warm(pk)})' if line else ''} | {line} | {cp:.2f} ({mb}) | {hwm:.2f} | {default} |")


table = "\n".join([
    "| cell | n x p, d | K | call, warm median s | line s | copies (MB above) | VmHWM copies | default threads s (ratio) |",
    "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    row("A1 R0", "100k x 100, 356", 2, A1, "60", f"{d1:.1f} ({d1 / t(A1):.2f})"),
    row("A2 R0", "100k x 100, 356", 3, A2, "65.0", f"{d2:.1f} ({d2 / t(A2):.2f})"),
    row("A3", "10k x 100", 2, N10, ""),
    row("A3", "30k x 100", 2, N30, ""),
    row("A3", "300k x 100", 2, N300, ""),
    row("A4", "100k x 20, 72", 2, P20, ""),
    row("A4", "100k x 300, 1,052", 2, A4P, "72.2 now; 144.5 under D4", f"{d4:.1f} ({d4 / t(A4P):.2f})"),
    row("A5 clustered", "100k x 100, 2,000 clusters", 2, CL, "60"),
])
# The A1, A2, A4 and A5 rows carry their three warm runs; bold the gate numbers.
table = re.sub(r"\| (A1 R0|A2 R0|A5 clustered|A4) \| ([^|]+) \| (\d) \| ([\d.]+) \(", lambda m: f"| {m[1]} | {m[2]} | {m[3]} | **{m[4]}** (", table)

notes = f"""Growth and extrapolation:

* **n:** the fitted exponent of time over the four ladder cells is **{n_exp:.2f}** (line 1.3). The
  least-squares line of peak on n is {icpt:.0f} MB + {slope * 1e3:.2f} KB per row, so
  **{at1m:,.0f} MB at 1M x 100** (line 8 GB).
* **p:** over (20, 100, 300) the fitted exponent is **{p_exp:.2f}** ({d_exp:.2f} against d) (line
  1.5). Locally it is {loc1:.2f} from 20 to 100 and {loc2:.2f} from 100 to 300; the asymptotic law
  is r^2. The fit's own exponent from 100 to 300 is 1.49 (1.3).
* The highest copy counts are at small n and small d: {c[N10][0]:.2f} at 10k x 100 and
  {c[P20][0]:.2f} at 100k x 20. There the fixed part dominates: the F (n, K) probability arrays,
  the (n, K, K) test-row forms, and n-vectors, about 60 MB at n = 100k. All are far under 8
  copies and 3 GB.

**Against rev 2.** The seams cost two more design passes per fold (2.12). Against rev 2's
readings (`callq2.out`, `finq.out`, `finq3.out`) the rev 3 times are {t(A1) / 13.9:.2f} x at A1,
{t(A2) / 43.3:.2f} x at A2, {a4 / 86.5:.2f} x at A4, {t(CL) / 26.7:.2f} x at A5 and
{t(N300) / 45.2:.2f} x at 300k; at 10k and 30k they are {t(N10) / 1.70:.2f} x and
{t(N30) / 5.25:.2f} x, inside the spread between queues. The copies rise by 0.01 to 0.14 against
rev 2 (A1 0.48 to {c[A1][0]:.2f}, A2 0.80 to {c[A2][0]:.2f}, p = 300 0.30 to {c[A4P][0]:.2f}):
`_stacks` returns all F folds, each holding J_k and its factor, before the engine runs. That is
2 F r^2 floats, 177 MB at p = 300. The engine releases each fold's pair after its dense work
(2.8), which took p = 300 from 0.49 copy to {c[A4P][0]:.2f} and A1 from 0.60 to {c[A1][0]:.2f}.
Every cell stays far inside its line.

Provenance (n3). Every copy count is a `memq3.out` reading on the final prototype
(`proto3/stream3.py`, which reuses `proto2/blockstack3.py`), one measured call after the import
warm-up, at one thread. Every time is a warm median of 3 from `callq3.out`: one process per cell,
nothing else running, the final code. Two earlier rev 3 runs are kept and not used:
`callq3_gather.out`, whose `information` gathered the training rows in Fortran order (A1
17.2 s, replaced by the contiguous-slice reader of 2.8), and `memq3_retained.out`, taken before
the per-fold release (A1 0.60 copy, p = 300 0.49). Rev 2's readings stay in `proto2/`."""

a4_where = f"""**Where A4's time goes** (`callq3.out` sections, the warm runs; `floor.py` for the BLAS rates):

* `_stacks`: the probabilities and score pass, the `information` pass, `eigvalsh` and the
  factor, about 25 s. The gradient, 1.6 s. The engine's pass 1, dense work and test rows,
  about 29 s. Pass 2, about 33 s.
* On one thread this machine runs a (997, 1,052) block syrk at 66 GFLOP/s and its GEMM at
  74 GFLOP/s. At those rates, ten folds of two syrk, the pass-2 GEMM, the test-row GEMM and the
  dense work (0.47 s a fold at r = 1,052) take **64.6 s**, as in rev 2. Rev 3 adds one
  `eigvalsh` per fold, 0.10 s at r = 1,052, so about 1 s.
* The other {a4 - 65.6:.0f} s are elementwise work on (B, d) and (B, r) blocks: the design block,
  the training-row selection, the weighted copies fed to syrk, the softmax, and the row forms
  from Y. Rev 2 spent 22 s there. The seams add two design passes per fold, which is the
  difference.
* The audit's line is 72.2 s. It leaves about 6.6 s for that work over ten folds of
  100k x 1,052. Fusing the row-form work (one product Y o Y, then one GEMM with [1, lambda])
  could plausibly halve the elementwise time. That gives an *estimate* of about 78 s, not a
  measured figure, and still over 72.2 s. So the plan does not claim that a cut reaches the
  line, and it asks D4."""


def exp_line():
    a1c, a1mb, a1h = c[A1]
    a2c, a2mb, a2h = c[A2]
    a4c, a4mb, a4h = c[A4P]
    l3c, l3mb, _ = c[L300]
    l1c, l1mb, _ = c[L100]
    return f"""* A1: {t(A1):.1f} s against 60 s; {a1c:.2f} copy ({a1mb} MB), VmHWM {a1h:.2f}; corrected ({mcall[A1]['nu2_correction']:.4f}).
* A2: {t(A2):.1f} s against 65.0 s ({t(A2) / 65.0:.2f} of the line); {a2c:.2f} copy ({a2mb} MB); corrected ({mcall[A2]['nu2_correction']:.4f}).
* A3: copies {c[N10][0]:.2f}, {c[N30][0]:.2f}, {c[A1][0]:.2f} and {c[N300][0]:.2f}; {at1m:,.0f} MB at 1M; n exponent {n_exp:.2f}.
* A4: {t(P20):.2f} s, {t(A1):.1f} s and {a4:.1f} s, p exponent {p_exp:.2f} (local {loc1:.2f} and {loc2:.2f}); at p = 300, {a4c:.2f} copy ({a4mb} MB), VmHWM {a4h:.2f}. The time is {ratio:.2f} x the fit: it passes the D4-yes line (144.5 s) and misses the current line (72.2 s) by a factor of {over:.2f}.
* A5: {t(CL):.1f} s against 60 s; {c[CL][0]:.2f} copy ({c[CL][1]} MB).
* B1: 100k x 300: head {t(L300):.2f} s and {l3c:.2f} copy, main 13.24 s and 3.64 copies. 100k x 100: head {t(L100):.2f} s and {l1c:.2f} copy, main 2.83 s and 3.74 copies. Keys `score_not_zero` and the bounds are equal on both.
* C: every key and every refusal text equal; worst 9.4e-14 on the corrections and 7.1e-14 on `psi_nu2`. C7 refuses `singular` on both, with the same text.
* C-scaled: the head within 1.4e-13 of its s = 1 value (`scaled3.out`).
* S: the four plug-in modules, 504 passed, none edited (`suite3.out`).
* D: A1 {d1:.1f} s ({d1 / t(A1):.2f} of one thread), A2 {d2:.1f} s ({d2 / t(A2):.2f}), A4 {d4:.1f} s ({d4 / t(A4P):.2f})."""


risk = f"""- **The p = 300 time line (D4).** The call takes {a4:.1f} s at one thread against a 72.2 s line.
  Its BLAS products and dense work alone take about 65.6 s at this machine's measured
  single-thread rates. The other {a4 - 65.6:.0f} s are elementwise block work, two design passes of
  it added by the seams. Fusing it is estimated to reach about 78 s, which is still over the line
  (2.10).
- **Three arms run at {t(A2) / 65.0:.2f} of their line** ({a2_margin:.1f} s of margin). A2's margin rests on
  the shared J and the joint factor. A regression in either shows in the gate.
- **The seams cost time.** Keeping main's seams costs {t(A1) / 13.9 - 1:.0%} at A1 and
  {a4 / 86.5 - 1:.0%} at A4 against rev 2 (2.10). The plan pays it: every mutation control keeps
  its reach."""

d4_rec = f"""  **Recommended: yes.** The call's cost is a fixed number of Gram-sized products per fold. That
  is less than the fit's own Newton iterations, and the measured ratio is {ratio:.2f}. The BLAS
  products and dense work alone take about 65.6 s on one thread, which leaves about 6.6 s under
  the 72.2 s line for ten folds of elementwise work over 100k x 1,052. The prototype spends
  {a4 - 65.6:.0f} s there, two design passes of it for main's seams. The plan's estimate for a fused
  kernel is about 78 s. That is an estimate, not a measurement, and the plan does not count on
  reaching 72.2 s. The row stays open until Eric answers."""

vals = {
    "SCALE_TABLE": table, "SCALE_NOTES": notes, "A4_WHERE": a4_where, "EXPECTED": exp_line(),
    "RISK_TIMES": risk, "D4_REC": d4_rec,
    "A1_T": f"{t(A1):.1f}", "A2_T": f"{t(A2):.1f}", "A2_MARGIN": f"{a2_margin:.1f}",
    "A4_T": f"{a4:.1f}", "A4_RATIO": f"{ratio:.2f}", "A4_OVER": f"{over:.2f}",
    "P_EXP": f"{p_exp:.2f}", "P_LOC1": f"{loc1:.2f}", "P_LOC2": f"{loc2:.2f}",
    "A5_T": f"{t(CL):.1f}", "B1_T": f"{t(L300):.2f}", "B1_C": f"{c[L300][0]:.2f}",
}
for name in sys.argv[1:]:
    p = Path(name)
    s = p.read_text()
    for k, v in vals.items():
        s = s.replace(f"@@{k}@@", v)
    p.write_text(s)
    print(name, "left:", re.findall(r"@@\w+@@", s), file=sys.stderr)
