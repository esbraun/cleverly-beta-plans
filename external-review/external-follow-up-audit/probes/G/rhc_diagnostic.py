"""RHC arithmetic only. Fixed public files and stored weights, no learner or estimator calls."""

import hashlib
import io
import json
from pathlib import Path
import random
import subprocess

import numpy as np
import pandas as pd


SEED = 61907
REV = "26cbbf6e90dcd0648c837c0d58568375291dd522"
BASE = f"https://raw.githubusercontent.com/CausalML/DoublyValidDoublySharpSensitivity/{REV}/Real_data/"
TRANSCRIPT = Path("runs/G-worked/rhc.jsonl")
DIGEST = "529d897dbfbc848aa37badd7b56c36c100c0662d9cefb340570f30cba437e732"
N = 5735
C = 1.959963984540054 / np.sqrt(N)
BP = 1e-4
MARGIN = 1e-4
RESIDUAL = 1e-6
TOL = 1e-10
COLS = ["lower", "upper", "lower.CI", "upper.CI"]


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields), allow_nan=False), flush=True)


def public(blob):
    path = blob["path"]
    raw = subprocess.check_output(["curl", "-fsS", "--max-time", "60", BASE + path])
    oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert oid == blob["sha"]
    emit("blob", path=path, sha=oid)
    return pd.read_csv(io.BytesIO(raw))


def inputs():
    assert TRANSCRIPT.with_suffix(".status").read_text().strip() == "0"
    raw = TRANSCRIPT.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    log = list(map(json.loads, raw.splitlines()))
    emit("source", sha256=DIGEST, seed=SEED, rev=REV)
    df, pred, results = [public(r) for r in log if r["event"] == "blob"]
    z, y = df.rhc.to_numpy(float), 1 - df.survival.to_numpy(float)
    assert len(z) == N and set(z) == set(y) == {0, 1} and z.sum() == 2184
    probs = {}
    for r in log:
        if r["event"] != "stack":
            continue
        key, w = r["outcome"], np.array(r["weights"])
        assert r["success"] and r["status"] == 0 and key not in probs
        assert w.shape == (6,) and min(w) >= 0 and abs(w.sum() - 1) < 1e-14
        x = pred.loc[pred.Outcome == key, ["boost", "svm", "forest", "lin"]].to_numpy(float)
        assert x.shape == (N, 4) and np.all((x >= 0) & (x <= 1))
        probs[key] = np.column_stack([x, np.zeros(N), np.ones(N)]) @ w
    e = probs["Z"]
    assert np.all((e > 0) & (e < 1))
    ref = results.loc[results.Method == "DVDS"].sort_values("Lambda")
    grid = ref.Lambda.to_numpy(float)
    assert np.max(abs(grid - np.array([*range(1000, 1501), *range(1510, 3001, 10)]) / 1000)) < 1e-14
    for name, a, b in (("lower", "lower.1", "upper.0"), ("upper", "upper.1", "lower.0")):
        assert np.max(abs((ref[name] - ref[a] + ref[b]).to_numpy(float))) < 1e-12
    arms = [(z, e, probs["Y1"]), (1 - z, 1 - e, probs["Y0"])]
    return log, y, arms, ref, grid


def component(y, arm, high, g, prev):
    t, p, mu = arm
    cutoff = lambda v: 1 - v/(1+v) if high else v/(1+v)
    q = (mu > cutoff(g)).astype(float)
    old = (mu > cutoff(prev)).astype(float)
    c0, c1 = (g, 1/g) if high else (1/g, g)
    slope = np.where(q == 1, c1, c0)
    kappa = q + slope * (mu - q)
    h = t * (1-p)/p
    # Residual of the active affine map, with no pseudo-outcome construction.
    score = t*y + (1-t)*kappa + h*slope*(y-mu)
    # Only r changes when the discrete indicator toggles at fixed kappa.
    jump = h * (1 - c1 + (c1 - c0)*y)
    step = (q-old)*jump
    # Independent direct check using the two endpoint values for the previous q.
    r_old = np.where(old == 1, 1 + c1*(y-1), c0*y)
    frozen = t*y + (1-t)*kappa + h*(r_old-kappa)
    assert np.max(abs(score - step - frozen)) < TOL
    candidates = (t == 1) & (abs(mu - cutoff(g)) <= MARGIN)
    return score, step, (1-2*q)*jump, candidates


def endpoints(score, sign):
    point = score.mean()
    return np.array([point, point + sign*C*score.std(ddof=1)])


def diagnose_gap(g, side, parts, targets, expected):
    """Screen on the contrast alone. Check both arm means and the outer limit separately."""
    sign = 1 if side else -1
    score = parts[0][0] - parts[1][0]
    gap = endpoints(score, sign) - expected
    arm_gap = np.array([x[0].mean() for x in parts]) - targets
    matches = checks = negative = count = shifted_matches = 0
    best = None
    for a, (_, _, toggle, mask) in enumerate(parts):
        for j in np.where(mask)[0]:
            count += 1
            change = (1 - 2*a)*toggle[j]
            if abs(gap[0] + change/N) > RESIDUAL:
                continue
            matches += 1
            changed = score.copy()
            changed[j] += change
            adjusted = endpoints(changed, sign) - expected
            separate = arm_gap.copy()
            separate[a] += toggle[j]/N
            error = float(max(abs(adjusted).max(), abs(separate).max()))
            # Corrupt only the held-out limit. The point screen cannot detect this.
            shifted_matches += int(max(abs(adjusted[1] - 2*BP), abs(separate).max()) <= RESIDUAL)
            best = error if best is None else min(best, error)
            if error <= RESIDUAL:
                checks += 1
                negative += int(abs(gap[0] - change/N) > BP)
    emit("gap", gamma=g, side=COLS[side], point_and_limit_gap=gap.tolist(),
         observed_arm_candidates=count, point_matches=matches, joint_matches=checks,
         shifted_limit_joint_matches=shifted_matches,
         joint_matches_with_wrong_sign_over_bp=negative, min_joint_error_after_point_match=best)


def main():
    random.seed(SEED)
    log, y, arms, ref, grid = inputs()
    published = ref[COLS].to_numpy(float)
    assert np.isfinite(published).all()
    calculated = np.empty_like(published)
    jumps = np.zeros((len(grid), 2))
    for side, columns in enumerate((["lower.1", "upper.0"], ["upper.1", "lower.0"])):
        targets = ref[columns].to_numpy(float)
        sign = 1 if side else -1
        for i, g in enumerate(grid):
            prev = grid[max(0, i-1)]
            parts = [component(y, arm, side != a, g, prev) for a, arm in enumerate(arms)]
            pair = endpoints(parts[0][0] - parts[1][0], sign)
            calculated[i, side::2] = pair
            jumps[i, side] = (parts[0][1] - parts[1][1]).mean()
            if max(abs(pair - published[i, side::2])) > BP:
                diagnose_gap(g, side, parts, targets[i], published[i, side::2])
        delta = np.diff(calculated[:, side])
        source_delta = np.diff(published[:, side])
        bad = sign*delta < -TOL
        original = sign*source_delta < -TOL
        frozen = delta - jumps[1:, side]
        for k in np.where(bad | original)[0]:
            emit("step", side=COLS[side], grid=grid[k:k+2].tolist(), archive=source_delta[k],
                 saved=delta[k], discrete=jumps[k+1, side], frozen=frozen[k])
        emit("reversals", side=COLS[side], archive=int(original.sum()), saved=int(bad.sum()),
             shared=int((original & bad).sum()), still_reversed_if_frozen=int((sign*frozen[bad] < -TOL).sum()),
             frozen_reversals_all_steps=int((sign*frozen < -TOL).sum()),
             nonzero_switch_on_reversals=int((abs(jumps[1:, side][bad]) > TOL).sum()))
    assert np.isfinite(calculated).all()
    same = ref["upper.1"].to_numpy(float) - ref["upper.0"].to_numpy(float)
    emit("pairing_control", nonbaseline=len(grid)-1,
         same_side_over_bp=int((abs(same[1:] - published[1:, 1]) > BP).sum()),
         opposite_side_over_bp=int((abs(calculated[1:, 1] - published[1:, 1]) > BP).sum()))
    for tag, table in (("saved", calculated), ("archive", published)):
        for col, prose in ((1, 1.23), (3, 1.12)):
            k = int(np.where(table[:, col] >= 0)[0][0])
            assert k > 0
            emit("crossing", table=tag, column=COLS[col], bracket=grid[k-1:k+1].tolist(),
                 values=table[k-1:k+1, col].tolist(), rounded=round(float(grid[k]), 2),
                 article=prose, at_article_grid=table[np.argmin(abs(grid-prose)), col],
                 later_negatives=int((table[k:, col] < 0).sum()))
    anchors = [r for r in log if r["event"] == "bounds"]
    assert len(anchors) == 6
    errs = []
    for row in anchors:
        i = np.argmin(abs(grid-row["gamma"]))
        assert abs(grid[i] - row["gamma"]) < 1e-14
        errs += [max(abs(table[i] - row[key])) for table, key in
                 ((calculated, "calculated"), (published, "reference"))]
    gaps = abs(calculated - published)
    mismatch = float(max(abs(gaps.max(axis=0) - log[-1]["max_gaps"])))
    counts = (gaps > BP).sum(axis=0).tolist()
    emit("complete", grid=len(grid), max_anchor_error=max(errs), max_gap_summary_error=mismatch,
         columns=COLS, gaps_over_bp=counts, expected=log[-1]["gaps_over_1bp"],
         max_gaps=gaps.max(axis=0).tolist(), threshold_window=MARGIN, match_tolerance=RESIDUAL)
    assert max(errs) < TOL and mismatch < TOL and counts == log[-1]["gaps_over_1bp"]


if __name__ == "__main__":
    main()
