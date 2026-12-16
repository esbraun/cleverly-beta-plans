"""Judge X143 part 5 cells from their .out files (plan-part3.md section 7).

  python judge5.py <cell.out>

Lines: per-refit cost (warm median of call wall / refits) <= 1.3 x the fit's warm median; for
C11 the control refit <= 1.3 x the fit and the checks (call - refit) <= max(60 s, 0.5 x fit).
Memory: the larger of the psutil peak and VmHWM above the pre-call RSS, maximum over the timing
and memory processes, <= 8 designs and <= 3 GB at 100k; the 30k-100k line through those maxima,
extrapolated to 1M rows, <= 8 GB.
"""

import json
import statistics
import sys

runs = {}
for line in open(sys.argv[1]):
    if line.startswith("{"):
        rec = json.loads(line)
        runs.setdefault(n, []).append((proc, rec))
    elif line.startswith("== "):
        _, cell, size, proc = line.split()[:4]
        n = int(size.rstrip("k")) * 1000
    elif line.startswith("SUMMARY"):
        summ = json.loads(line[len("SUMMARY "):])
        runs.setdefault(("fit", n), summ["fit_warm_median_s"])
        runs.setdefault(("design", n), summ["design_MB"])

mem, ok = {}, True
for n in (100000, 30000):
    fit = runs[("fit", n)]
    timing = [r for p, r in runs[n] if p == "timing"]
    warm = timing[1:]
    assert all(r["error"] is None for p, r in runs[n]), "a call errored"
    per_refit = statistics.median(r["call_s"] / r["refits"] for r in warm)
    mem[n] = max(max(r["peak_MB"], r["hwm_MB"]) for p, r in runs[n])
    design = runs[("design", n)]
    row = {
        "n": n,
        "fit_s": round(fit, 3),
        "refits": warm[0]["refits"],
        "call_s": statistics.median(r["call_s"] for r in warm),
        "per_refit_s": round(per_refit, 3),
        "per_refit_x_fit": round(per_refit / fit, 3),
        "mem_MB": mem[n],
        "mem_designs": round(mem[n] / design, 2),
    }
    if cell == "c11":
        refit = statistics.median(r["refit_s"] for r in warm)
        checks = statistics.median(r["outside_refits_s"] for r in warm)
        row.update(refit_s=refit, refit_x_fit=round(refit / fit, 3), checks_s=checks,
                   checks_line_s=max(60.0, 0.5 * fit))
        if n == 100000:
            ok &= refit <= 1.3 * fit and checks <= max(60.0, 0.5 * fit)
    elif n == 100000:
        ok &= per_refit <= 1.3 * fit
    if n == 100000:
        ok &= mem[n] <= 8 * design and mem[n] <= 3000
    print(json.dumps(row))
slope = (mem[100000] - mem[30000]) / 70000
at_1m = mem[100000] + slope * 900000
ok &= at_1m <= 8000
print(json.dumps({"cell": cell, "ladder_MB_per_1k_rows": round(slope * 1000, 2),
                  "extrapolated_1M_GB": round(at_1m / 1000, 2), "verdict": "PASS" if ok else "MISS"}))
