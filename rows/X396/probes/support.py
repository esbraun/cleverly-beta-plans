"""Scan first fixtures for the archived X334 set plus G41. Run again with retry and weighted."""

import json
import sys
import warnings

warnings.filterwarnings("ignore")


def fit(i):
    import warnings

    warnings.filterwarnings("ignore")
    import importlib

    from cleverly.estimators import TMLE
    from tests.studies import support_cases as s

    seq = importlib.import_module(
        "cleverly.longitudinal.estimator"
    )._SequentialEstimator
    case = s.CASES[i]
    try:
        got = None
        err = ""
        for engine in (seq, TMLE):

            def at(self, data, *a, **k):
                raise s._Stopped((self, data, a, k))

            try:
                got = s._run_until(case, engine, "fit", at)
                break
            except TimeoutError:
                raise
            except BaseException as x:
                err = type(x).__name__ + str(x)[:80]
        if got is None:
            try:
                b = case.build()
            except TimeoutError:
                raise
            except BaseException as x:
                return case.row, case.cell, "NOFIT " + err + str(x)[:60], []
            if not isinstance(b, tuple):
                return case.row, case.cell, "NOFIT " + err, []
            e0, d0, names = b
            if hasattr(e0, "estimands"):
                import copy

                e0 = copy.copy(e0)
                e0.estimands = tuple(names)
            got = (e0, d0, (), {})
        e, d, a, k = got
        if "retry" in sys.argv and case.row in ("G48.cross_fitted", "G49.cross_fitted"):
            e.n_folds = 5
        if "retry" in sys.argv and case.row == "T20":
            from tests.studies import canonical_stochastic_regimes as sr

            r = sr.fit_cleverly(sr.draw_scenario("binary_known_stochastic", 2000, 0)[0])
        else:
            r = e.fit(d, *a, **k)
        if hasattr(r, "single") and not hasattr(r, "estimates"):
            r = next(iter(r.values())) if "retry" in sys.argv else r.single()
        out = []
        for n, x in r.estimates.items():
            if x.scale != "difference" or not x.supplies_inference:
                continue
            rec = (
                None
                if x.components is None
                else [c._record is not None for c in x.components]
            )
            out.append(
                (
                    n,
                    x.support.label,
                    x.outcome_family,
                    x.bounds,
                    x.n_clusters < x.n,
                    rec,
                    x.interval_scale,
                    x.reference_df is not None or x.curve_t_reference,
                    x.transform is not None,
                )
            )
        return (
            case.row,
            case.cell,
            "ok " + type(e).__name__ + " rep%s" % getattr(e, "repeats", 1),
            out,
        )
    except TimeoutError:
        return case.row, case.cell, "TIMEOUT", []
    except BaseException as x:
        return case.row, case.cell, "ERR " + type(x).__name__ + " " + str(x)[:120], []


if __name__ == "__main__":
    import _thread
    import subprocess
    import threading
    from pathlib import Path

    from tests.studies import support_cases as s

    seen = {}
    for i, c in enumerate(s.CASES):
        seen.setdefault(c.row, i)
    path = Path(__file__).with_suffix(".txt")
    archive = "8269e88d63:rows/X334/evidence-review/flag-build/record_scan.jsonl"
    old = subprocess.check_output(["git", "show", archive], cwd=path.parent, text=True)
    names = {json.loads(l)[0] for l in old.splitlines()}
    done = (
        {json.loads(line)[0] for line in path.read_text().splitlines()}
        if path.exists()
        else set()
    )
    retry = {
        "T20",
        "T48",
        "T49.intermediate",
        "T50.intermediate",
        "G48.cross_fitted",
        "G49.cross_fitted",
    }
    if "retry" in sys.argv:
        done = set(seen) - retry
        path = path.with_name("retry.txt")
    if "weighted" in sys.argv:
        done = set(seen) - {"T49.weighted"}
        path = path.with_name("weighted.txt")
    with path.open("a", newline="\n") as out:
        for name, i in sorted(seen.items()):
            if name in done or not (name in names or name.startswith("G41")):
                continue
            timer = threading.Timer(
                180 if "weighted" in sys.argv else 35, _thread.interrupt_main
            )
            timer.start()
            try:
                row = fit(i)
            except KeyboardInterrupt:
                row = [name, "", "timeout", []]
            finally:
                timer.cancel()
            print(json.dumps(row), file=out, flush=True)
