"""Judge X143 part 5 cells from their .out files (plan-part3.md section 7, README amendment).

  python judge5.py <cell.out> [diag_fitmem3.out]

Time: per-refit cost (warm median of call wall / refits) <= 1.3 x the fit's warm median; for C11
the control refit <= 1.3 x the fit and the checks (call - refit) <= max(60 s, 0.5 x fit).

Memory ("total"): the larger of the psutil peak and VmHWM above the pre-call RSS, maximum over a
size's timing and memory processes.  Original rule: <= 8 designs and 3 GB at 100k, and the
30k-100k ladder at 1M <= 8 GB.  C12 under the amendment (given the fit-memory file): the total
keeps its R0 limits; the increment (total less the median plain-fit peak of the same kind and
size) <= 8 designs and 3 GB at 100k and its ladder <= 8 GB at 1M; the total ladder is reported,
not judged; no accumulation: growth_MB (last third of the refits against the first third) <=
0.5 design at both sizes.
"""

import json
import statistics
import sys


def ladder(at30, at100):
    slope = (at100 - at30) / 70000
    return round((at100 + slope * 900000) / 1000, 2)


runs = {}
for line in open(sys.argv[1]):
    if line.startswith("{"):
        runs.setdefault(n, []).append((proc, json.loads(line)))
    elif line.startswith("== "):
        _, cell, size, proc = line.split()[:4]
        n = int(size.rstrip("k")) * 1000
    elif line.startswith("SUMMARY"):
        summ = json.loads(line[len("SUMMARY "):])
        runs.setdefault(("fit", n), summ["fit_warm_median_s"])
        runs.setdefault(("design", n), summ["design_MB"])

fitmem = {}
if len(sys.argv) > 2:
    for line in open(sys.argv[2]):
        if line.startswith("FITMEM"):
            r = json.loads(line[len("FITMEM "):])
            fitmem.setdefault((r["kind"], r["n"]), []).append(max(r["peak_MB"], r["hwm_MB"]))
kind = "vec" if cell == "c12d" else "ate" if cell == "c11" else "mtp"

total, inc, ok_time, ok_total_r0, ok_inc, ok_growth = {}, {}, True, True, True, True
has_growth = False
for n in (100000, 30000):
    fit = runs[("fit", n)]
    design = runs[("design", n)]
    warm = [r for p, r in runs[n] if p == "timing"][1:]
    assert all(r["error"] is None for p, r in runs[n]), "a call errored"
    per_refit = statistics.median(r["call_s"] / r["refits"] for r in warm)
    total[n] = max(max(r["peak_MB"], r["hwm_MB"]) for p, r in runs[n])
    growth = [r.get("growth_MB") for p, r in runs[n] if r.get("growth_MB") is not None]
    row = {"n": n, "fit_s": round(fit, 3), "refits": warm[0]["refits"],
           "call_s": statistics.median(r["call_s"] for r in warm),
           "per_refit_s": round(per_refit, 3), "per_refit_x_fit": round(per_refit / fit, 3),
           "total_MB": total[n], "total_designs": round(total[n] / design, 2)}
    if growth:
        row.update(growth_max_MB=max(growth), growth_max_designs=round(max(growth) / design, 3))
        ok_growth &= max(growth) <= 0.5 * design
        has_growth = True
    if (kind, n) in fitmem:
        refit_peak = statistics.median(fitmem[(kind, n)])
        inc[n] = total[n] - refit_peak
        row.update(refit_peak_MB=refit_peak, increment_MB=inc[n],
                   increment_designs=round(inc[n] / design, 3))
        if n == 100000:
            ok_inc &= inc[n] <= 8 * design and inc[n] <= 3000
    if cell == "c11":
        refit = statistics.median(r["refit_s"] for r in warm)
        checks = statistics.median(r["outside_refits_s"] for r in warm)
        row.update(refit_s=refit, refit_x_fit=round(refit / fit, 3), checks_s=checks,
                   checks_line_s=max(60.0, 0.5 * fit))
        if n == 100000:
            ok_time &= refit <= 1.3 * fit and checks <= max(60.0, 0.5 * fit)
    elif n == 100000:
        ok_time &= per_refit <= 1.3 * fit
    if n == 100000:
        ok_total_r0 &= total[n] <= 8 * design and total[n] <= 3000
    print(json.dumps(row))

total_ladder = ladder(total[30000], total[100000])
out = {"cell": cell, "total_ladder_1M_GB": total_ladder,
       "original_rule": "PASS" if ok_time and ok_total_r0 and total_ladder <= 8 else "MISS"}
if inc:
    inc_ladder = ladder(inc[30000], inc[100000])
    out.update(increment_ladder_1M_GB=inc_ladder,
               growth_ok=ok_growth if has_growth else "not recorded")
    passed = ok_time and ok_total_r0 and ok_inc and inc_ladder <= 8 and ok_growth
    out["amended_rule"] = ("PASS" if passed and has_growth else
                           "PASS (no-accumulation not recorded)" if passed else "MISS")
print(json.dumps(out))
