"""Revision F18's calibration controls on development draws (step 6).

Fits the control cells ``M1_identity``, ``M2_shuffled``, ``M3_complement`` and ``null_v_only``
and ``scale_L0.0065_noid`` as shipped, through the study's own ``one_rep`` at the step 6 library
commit, on D-F18-2's development stream ``[18, 5, root, rep]`` with ``root`` the shipped cell's
(each control refits the shipped cell's draws, as in the registered run; never the registered
stream), and reads each control as ``summarize`` reads it (``control_reading``, paired with the
shipped fits). The readings are the controls' forecast inputs (``inputs()["mutations"]``), with
the paired width ratio's bootstrap SD (2,000 resamples of the draws).

Usage, from the cleverly-tmle checkout::

    PYTHONPATH=src:. python <this file> <out.json> <reps> <jobs>
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tests.studies import sparse_arm_support as s

CELLS = ("M1_identity", "M2_shuffled", "M3_complement", "null_v_only", "scale_L0.0065_noid")
NAMES = {"M1_identity": "M1", "M2_shuffled": "M2", "M3_complement": "M3", "null_v_only": "null"}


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
        for name, rep, row, err in ex.map(one, tasks, chunksize=4):
            if row is None:
                errors.append((name, rep, err))
            else:
                rows[name].append((rep, row))
    out: dict = {"reps": reps, "stream": "[18, 5, root(scale_L0.0065_noid), rep]", "errors": errors[:20]}
    raws = {}
    for name in CELLS:
        cell = s.BY_NAME[name]
        got = sorted(rows[name], key=lambda t: t[0])
        raw = {f: np.array([[r[e][f] for e in cell.estimands] for _rep, r in got], float) for f in s.FIELDS}
        raw["errors"] = np.array([""] * len(got))
        raw["reps"] = np.array([rep for rep, _r in got])
        raws[name] = raw
    base = raws["scale_L0.0065_noid"]
    cell = s.BY_NAME["scale_L0.0065_noid"]
    read = {}
    for est in ("ey1", "ate"):
        z = s.arrays(cell, base, est)
        mask = (z["sup"] == 1) & np.isfinite(s.half_width(z))
        read[est] = s.coverage(mask, s.covers(z)) | s.se_ratio(z, mask, s.boot_seed(cell.name, est))
    out["scale_L0.0065_noid"] = {"readings": read}
    rng = np.random.default_rng(20261221)
    for name, key in NAMES.items():
        got = s.control_reading(key, raws[name], base)
        inputs = {}
        for est, r in got["readings"].items():
            lo, hi = r["ratio_ci"]
            row = {"N": len(raws[name]["reps"]), "n": r["n"], "x": int(round(r["coverage"] * r["n"])),
                   "r": r["ratio"], "sb": (hi - lo) / (2 * s.Z_CONF)}
            if key != "null":
                hc = s.half_width(s.arrays(s.BY_NAME[name], raws[name], est))
                hb = s.half_width(s.arrays(cell, base, est))
                ok = np.isfinite(hc) & np.isfinite(hb)
                hc, hb = hc[ok], hb[ok]
                idx = rng.integers(0, hc.size, size=(2000, hc.size))
                boots = hc[idx].mean(axis=1) / hb[idx].mean(axis=1)
                row |= {"width_ratio": r["width_ratio"], "width_sb": float(boots.std(ddof=1))}
            inputs[est] = row
        out[key] = got | {"inputs": inputs}
    json.dump(out, open(out_path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
