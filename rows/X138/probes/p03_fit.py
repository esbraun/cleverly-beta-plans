"""X138 p03: fit the declared cost-model forms to the p02 grid and judge them (plan.md, "Calibration").

Usage: python rows/X138/probes/p03_fit.py rows/X138/probes/p02-records/*.jsonl

Per (member, task), on the grid's CPU seconds (log scale, repeats as separate rows):
- form (i):  log s = log c + a log rows + b log width
- form (ii): form (i) + ab log rows log width
The form with the smaller leave-one-out RMSE on the grid is chosen before any holdout is read.
Then each holdout's measured CPU seconds must be within a factor of 1.5 of the chosen model.
If one fails, the other form is fitted and judged once on the reserve point. Also runs the
mutation control: the forest's row exponent lowered by 0.3 with c refitted on the grid must miss
a 90k holdout by more than the factor. Prints the MemberCost constants for _cost.COSTS.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict

import numpy as np

FACTOR = 1.5


def design(rows: np.ndarray, width: np.ndarray, form: str) -> np.ndarray:
    lr, lw = np.log(rows), np.log(width)
    cols = [np.ones_like(lr), lr, lw]
    if form == "ii":
        cols.append(lr * lw)
    return np.column_stack(cols)


def fit(rows, width, secs, form):
    beta, *_ = np.linalg.lstsq(design(rows, width, form), np.log(secs), rcond=None)
    return beta


def predict(beta, rows, width, form):
    return np.exp(design(np.atleast_1d(rows).astype(float), np.atleast_1d(width).astype(float), form) @ beta)


def loo(rows, width, secs, form):
    errs = []
    for i in range(rows.size):
        keep = np.arange(rows.size) != i
        beta = fit(rows[keep], width[keep], secs[keep], form)
        errs.append(np.log(predict(beta, rows[i], width[i], form)[0] / secs[i]))
    return float(np.sqrt(np.mean(np.square(errs))))


def main() -> None:
    records = [json.loads(line) for path in sys.argv[1:] for line in open(path)]
    groups = defaultdict(list)
    for r in records:
        groups[(r["member"], r["task"])].append(r)
    constants = {}
    verdicts = []
    for key in sorted(groups):
        rs = groups[key]
        grid = [r for r in rs if r["set"] == "grid"]
        rows = np.array([r["rows"] for r in grid], float)
        width = np.array([r["width"] for r in grid], float)
        secs = np.array([max(r["cpu_s"], 0.01) for r in grid], float)
        scores = {form: loo(rows, width, secs, form) for form in ("i", "ii")}
        chosen = min(scores, key=scores.get)
        beta = fit(rows, width, secs, chosen)
        print(f"\n{key}: LOO RMSE (log) i={scores['i']:.3f} ii={scores['ii']:.3f}; chosen {chosen}; beta={np.round(beta, 4).tolist()}")
        passed = True
        for r in [r for r in rs if r["set"] == "holdout"]:
            pred = predict(beta, r["rows"], r["width"], chosen)[0]
            ratio = pred / max(r["cpu_s"], 0.01)
            ok = 1 / FACTOR <= ratio <= FACTOR
            passed &= ok
            print(f"  holdout {r['rows']}x{r['width']}: measured {r['cpu_s']:.1f}s predicted {pred:.1f}s ratio {ratio:.3f} {'PASS' if ok else 'FAIL'}")
        final_form, final_beta = chosen, beta
        if not passed:
            other = "ii" if chosen == "i" else "i"
            beta2 = fit(rows, width, secs, other)
            reserve = [r for r in rs if r["set"] == "reserve"]
            ok2 = bool(reserve)
            for r in reserve:
                pred = predict(beta2, r["rows"], r["width"], other)[0]
                ratio = pred / max(r["cpu_s"], 0.01)
                ok2 &= 1 / FACTOR <= ratio <= FACTOR
                print(f"  reserve (form {other}) {r['rows']}x{r['width']}: measured {r['cpu_s']:.1f}s predicted {pred:.1f}s ratio {ratio:.3f} {'PASS' if ok2 else 'FAIL'}")
            # Shown, not judged (review 2): the shipped fallback form on the 90k holdouts.
            for r in [r for r in rs if r["set"] == "holdout"]:
                pred = predict(beta2, r["rows"], r["width"], other)[0]
                ratio = pred / max(r["cpu_s"], 0.01)
                print(f"  holdout (form {other}, shown only) {r['rows']}x{r['width']}: measured {r['cpu_s']:.1f}s predicted {pred:.1f}s ratio {ratio:.3f}")
            if ok2:
                final_form, final_beta, passed = other, beta2, True
        verdicts.append((key, passed, final_form))
        if passed:
            constants[key] = (final_form, final_beta)
        if key[0] == "random_forest":
            # Mutation control: row exponent 0.3 lower, intercept refitted on the grid.
            mut = final_beta.copy()
            mut[1] -= 0.3
            resid = np.log(secs) - design(rows, width, final_form) @ mut
            mut[0] += resid.mean()
            for r in [r for r in rs if r["set"] == "holdout"]:
                pred = predict(mut, r["rows"], r["width"], final_form)[0]
                ratio = pred / max(r["cpu_s"], 0.01)
                missed = not (1 / FACTOR <= ratio <= FACTOR)
                print(f"  mutation control holdout {r['rows']}x{r['width']}: ratio {ratio:.3f} {'MISSES (control works)' if missed else 'WITHIN (control fails)'}")
    print("\nVerdicts:")
    for key, passed, form in verdicts:
        print(f"  {key}: {'accepted' if passed else 'UNPRICED'} (form {form})")
    print("\nCOSTS = {")
    for (member, task), (form, b) in sorted(constants.items()):
        ab = f", ab={b[3]:.6f}" if form == "ii" else ""
        print(f'    ("{member}", "{task}"): MemberCost(log_c={b[0]:.6f}, a={b[1]:.6f}, b={b[2]:.6f}{ab}),')
    print("}")


if __name__ == "__main__":
    main()
