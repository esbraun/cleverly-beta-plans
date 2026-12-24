"""One original X314 S fit only. No bypass, alternative solver, or study runner.

Requires explicit permission to reconstruct the sample from its seeds. The stored
records contain summaries only. Use Python 3.13 -I -B in a fresh process, with
--baseline pointing at a clean e8935ffeb594 checkout. Output goes only to stdout.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch


PLANS = "11b74042d4ff8ff071ec7dd1577ca52632db090d"
BASE = "e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e"


def git(directory, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(directory), *args])


def record(draw):
    folder = "rows/X314/pilot-data/pilot"
    root = Path(__file__).resolve().parents[2]
    entry = json.loads(git(root, "show", f"{PLANS}:{folder}/S-{draw:05}.json"))
    row = entry["row"]
    payload = json.dumps(row, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    if hashlib.sha256(payload.encode()).hexdigest() != entry["sha256"]:
        raise ValueError("pilot digest mismatch")
    if (row["setting"], row["phase"], row["n"], row["draw"]) != ("S", "pilot", 8000, draw):
        raise ValueError("unexpected fixture")
    return row


def check(expected, actual, path):
    if isinstance(expected, dict) and expected.keys() == actual.keys():
        for key, value in expected.items():
            check(value, actual[key], f"{path}.{key}")
    elif isinstance(expected, list) and len(expected) == len(actual):
        for i, value in enumerate(expected):
            check(value, actual[i], f"{path}[{i}]")
    elif isinstance(expected, float) and math.isclose(expected, actual, rel_tol=1e-8, abs_tol=1e-10):
        return
    elif expected != actual:
        raise ValueError(f"baseline mismatch {path}: expected {expected!r}, got {actual!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draw", type=int, required=True, choices=(7, 35, 44))
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--reconstruct-from-seeds", action="store_true", required=True)
    args = parser.parse_args()
    baseline = args.baseline.resolve()
    if sys.version_info[:2] != (3, 13) or not sys.flags.isolated or not sys.dont_write_bytecode:
        parser.error("use Python 3.13 -I -B")
    if git(baseline, "rev-parse", "HEAD").decode().strip() != BASE or git(
        baseline, "status", "--porcelain", "--untracked-files=all", "--", "src", "tests"
    ):
        parser.error("need clean baseline source and tests at " + BASE)
    row = record(args.draw)
    for name in ("OMP", "MKL", "OPENBLAS", "NUMEXPR"):
        os.environ[name + "_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    sys.path[:0] = [str(baseline / "src"), str(baseline)]

    import numpy as np
    from cleverly.estimators import targeting
    from cleverly.fluctuation import mechanism
    from tests.studies import drtmle_sparse_support_laws as laws

    for module in (targeting, mechanism, laws):
        if not Path(module.__file__).resolve().is_relative_to(baseline):
            raise ImportError(f"unexpected source for {module.__name__}")
    frame, cov = laws.draw("S", row["n"], row["draw_seed"])
    low = frame.v.to_numpy() == 0
    treatment = frame.A.to_numpy()
    counts = np.bincount((2 * frame.v + frame.A).to_numpy(dtype=int), minlength=4)
    check(row["diagnostics"]["splits"]["full"], counts.tolist(), "sample")
    steps = []
    original = targeting.solve_bounded_mechanism
    plain = mechanism.solve_mechanism
    root = mechanism.optimize.root
    closing = targeting._close_at_frozen_reductions
    rescore = targeting._reduced_mechanism_score
    phase = "outer"
    last = None

    def close(*args, **kwargs):
        nonlocal phase
        phase = "closing"
        return closing(*args, **kwargs)

    def settled(*args, **kwargs):
        score, scale = rescore(*args, **kwargs)
        if steps:
            steps[-1].setdefault("updated_scores", []).append(score.tolist())
        return score, scale

    def observe(a, g, h, w, **kwargs):
        nonlocal last
        if not np.array_equal(a, treatment) or (last is not None and not np.array_equal(g, last)):
            raise ValueError("unexpected row order or discontinuity between mechanism steps")
        bounds = kwargs["bounds"]
        start = np.clip(g, *bounds)
        initial = start[low].mean() if not steps else steps[0]["start"]["mean"]

        def describe(raw):
            p = np.clip(raw, *bounds)
            delta = np.abs(p - start)
            return dict(mean=float(p[low].mean()), ratio=float(p[low].mean() / initial),
                        calibration=float((a[low] / p[low]).mean()),
                        low_pinned=int((p[low] == bounds[0]).sum()),
                        max_abs_low_change=float(delta[low].max()),
                        max_abs_change=float(delta.max()), changed=int(np.count_nonzero(delta)))

        step = dict(phase=phase, index=1 + sum(s["phase"] == phase for s in steps),
                    bounds=list(map(float, bounds)), start=describe(g), route="plain")

        def warm(*args, **kw):
            result = plain(*args, **kw)
            step["plain_clipped"] = describe(result.propensity)
            step["plain_epsilon"] = result.epsilon.tolist()
            if np.any((result.propensity < bounds[0]) | (result.propensity > bounds[1])):
                step["route"] = "warm"
            return result

        def hybrid(*args, **kw):
            step["route"] = "hybr"
            return root(*args, **kw)

        with patch.object(mechanism, "solve_mechanism", warm), patch.object(
            mechanism.optimize, "root", hybrid
        ):
            solved = original(a, g, h, w, **kwargs)
        last = solved.propensity.copy()
        step.update(returned=describe(last), epsilon=solved.epsilon.tolist(),
                    frozen_score=solved.score.tolist(), converged=bool(solved.converged),
                    max_abs_logit_tilt_low=float(np.abs(h[low] @ solved.epsilon).max()))
        steps.append(step)
        return solved

    with patch.object(targeting, "solve_bounded_mechanism", observe), patch.object(
        targeting, "_reduced_mechanism_score", settled
    ), patch.object(
        targeting, "_close_at_frozen_reductions", close
    ):
        result = laws.fit_sample("S", (frame, cov), row["fold_seed"], check_bypass=False)
    for key in ("EY1", "ATE"):
        check(row[key], result[key], key)
    for key in ("splits", "exit_reason", "rounds", "converged", "scores"):
        check(row["diagnostics"][key], result["diagnostics"][key], key)
    if sum(s["phase"] == "outer" for s in steps) != row["diagnostics"]["rounds"]:
        raise ValueError("unexpected outer solve count")
    print(json.dumps(dict(draw=args.draw, baseline=BASE, pilot=PLANS, bypass=False,
                          exit_reason=result["diagnostics"]["exit_reason"], steps=steps),
                     allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
