"""X173 p08: refute(reassignment=ReassignmentLaw(...)) with invalid fields (P9, P21).

Every refusal must precede every refit; an invalid field must not crash mid-run or run silently.
Usage: python -I p08_reassign_law.py -> results/p08_reassign_law.json
"""

import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "/home/user/cleverly-tmle")
OUT = HERE.parent / "results" / "p08_reassign_law.json"


def main():
    warnings.simplefilter("ignore")
    import cleverly.validation as cv
    from _law import fit, frame

    f = frame(400, 17308, kind="gaussian")
    r = fit(f, kind="gaussian", cross_fit=False, seed=17308)
    cases = {"folds-0": dict(folds=0), "folds-1": dict(folds=1), "folds-2.5": dict(folds=2.5),
             "folds-500": dict(folds=500), "effect-bogus": dict(effect="bogus"),
             "effect-nan": dict(effect=float("nan")), "library-bad": dict(library=(("x", "nope"),)),
             "library-empty": dict(library=())}
    rows = []
    for name, kw in cases.items():
        calls = []
        try:
            rep = r.diagnostics.refute(tests=("reassignment",), n_replicates=10, random_state=1,
                                       reassignment=cv.ReassignmentLaw(**kw),
                                       progress=lambda *a, **k: calls.append(1))
            t = rep["reassignment"]
            row = {"case": name, "ran": True, "rung": t.rung, "passed": t.passed, "n_failed": t.n_failed}
        except Exception as e:  # noqa: BLE001
            row = {"case": name, "ran": False, "error": type(e).__name__, "message": str(e)[:300],
                   "draws_before": len(calls)}
        rows.append(row)
        print(row, flush=True)
        OUT.write_text(json.dumps(rows, indent=1, default=str))


if __name__ == "__main__":
    main()
