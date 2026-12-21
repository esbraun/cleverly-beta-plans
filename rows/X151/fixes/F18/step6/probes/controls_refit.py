"""Refit check of the controls the dev records cannot replay (step 6, B-1).

``att_weight`` (``mix6_noid`` ATT) and ``weights_ignored`` (``C4`` EY1) recount the arm with other
weights, which the step 5c records do not hold, so this refits each cell's first ``reps`` dev
draws (D-F18-2's dev stream ``[18, 5, root, rep]``, the draws the step 5c records hold; never
the registered stream) through the study's own ``one_rep`` and probe, at the library's shipped
constants (cleverly-tmle step 5e), and reads each control as ``summarize`` reads it. It also
reads ``wrong_arm`` (``L0.02_id`` EY1) the same way, as a check of the record re-read.

Usage, from the cleverly-tmle checkout at the 5e commit::

    PYTHONPATH=src:. python <this file> <out.json> <reps> <jobs>
"""

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats

from tests.studies import sparse_arm_support as s

CELLS = ("mix6_noid", "C4", "L0.02_id")


def dev_seeds(cell: str, rep: int):
    draw_ss, fold_ss, _noise = np.random.SeedSequence([18, 5, s.seed_root(cell), rep]).spawn(3)
    random_state = int(fold_ss.generate_state(1, dtype=np.uint32)[0] % (2**31 - 1))
    return np.random.default_rng(draw_ss), random_state


def one(task):
    name, rep = task
    s.replicate_seeds = dev_seeds
    try:
        return name, rep, s.one_rep(s.BY_NAME[name], rep), ""
    except Exception as exc:  # noqa: BLE001
        return name, rep, None, repr(exc)


def main() -> None:
    out_path, reps, jobs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    tasks = [(c, r) for c in CELLS for r in range(reps)]
    rows: dict[str, list] = {c: [] for c in CELLS}
    errors = []
    with ProcessPoolExecutor(jobs) as ex:
        for name, rep, row, err in ex.map(one, tasks, chunksize=8):
            if row is None:
                errors.append((name, rep, err))
            else:
                rows[name].append(row)
    out: dict = {"reps": reps, "errors": errors[:20], "n_errors": len(errors)}
    for name, est in (("mix6_noid", "att"), ("L0.02_id", "ey1")):
        mut = "att_weight" if name == "mix6_noid" else "wrong_arm"
        z = {f: np.array([r[est][f] for r in rows[name]], float) for f in s.FIELDS}
        mask = s.supported(z, f"{mut}_") & ~s.supported(z)
        got = s.coverage(mask, s.covers(z, f"{mut}_"))
        R = s.BY_NAME[name].R
        share = got["n"] / max(len(rows[name]), 1)
        enough = float(stats.binom.sf(s.NEWLY_SUPPORTED_MIN - 1, R, share))
        out[mut] = {
            "cell": name,
            "est": est,
            "n": got["n"],
            "coverage": got["coverage"],
            "lower99": got["cov_ci"][0],
            "expected_registered": R * share,
            "p_fire_registered": s.p_fail(got["coverage"] * got["n"], got["n"], R * share) * enough
            if got["n"]
            else 0.0,
            # A deterministic reading on the counts, as weights_ignored is read: the labelled
            # share as shipped and under the mutation.
            "labelled_share_shipped": float(np.mean(z["lab"] == 1)),
            "labelled_share_mutated": float(np.mean(z[f"{mut}_lab"] == 1)),
        }
    ests = s.BY_NAME["C4"].estimands
    raw = {f: np.array([[r[e][f] for e in ests] for r in rows["C4"]], float) for f in s.FIELDS}
    raw["errors"] = np.array([""] * len(rows["C4"]))
    out["weights_ignored"] = s.c4_reading(raw)
    json.dump(out, open(out_path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
