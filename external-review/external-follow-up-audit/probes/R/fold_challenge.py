"""X148-F7 independent variance check after a literal repeat. See R-fold-challenge.md."""

import json
import sys
import traceback
import warnings
from math import fsum
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # isolated interpreter
from cluster_fold import fixture

RUNS = HERE.parents[1] / "runs" / "R"
KEYS = ("ate", "ey1", "ey0", "ey1-ey0")
KAPPA = 2.4207294103470627  # _inference_status.py:204, z_.975 at full precision


def close(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return bool(x.shape == y.shape and np.isfinite(x).all() and np.isfinite(y).all()
                and np.all(np.abs(x - y) <= 1e-15 + 1e-12 * np.abs(y)))


def read(stem):
    rows = [json.loads(line) for line in (RUNS / (stem + ".jsonl")).read_text().splitlines()]
    if [r["V"] for r in rows] != [4, 5]:
        raise ValueError(stem)
    return rows


def same(x, y):
    if isinstance(y, dict):
        return x.keys() == y.keys() and all(same(x[k], y[k]) for k in y)
    if isinstance(y, list):
        return len(x) == len(y) and all(same(a, b) for a, b in zip(x, y, strict=True))
    return close(x, y) if isinstance(y, float) else x == y


def leverage(report, ids):
    # Use raw OOF predictions and the fit's bounds. Do not read reported counts or variances.
    prop = report.repeats[0].nuisance.propensity
    if not prop.simplex or set(prop.arms) != {0., 1.}:
        raise ValueError("expected two arms on the simplex")
    p = np.asarray(prop.values)[:, tuple(prop.arms).index(1.)]
    a = np.asarray(report.data.treatment)
    if p.shape != (400,) or not np.isfinite(p).all() or a.shape != (400,) or set(a) != {0, 1}:
        raise ValueError("invalid treatment or propensity")
    if not np.all(np.asarray(report.data.weights) == 1) or not any(
            len(set(a[ids == j])) > 1 for j in range(40)):
        raise ValueError("expected unit weights and treatment varying within clusters")
    g = np.clip(p, *report.config.g_bounds)
    arms = []
    for arm, prob in ((1, g), (0, 1 - g)):
        mass = np.where(a == arm, 1.0 / prob**2, 0.0)
        totals = [fsum(mass[ids == j]) for j in range(40)]
        numer = fsum(mass)**2
        arms.append([numer / fsum(t*t for t in totals), numer / fsum(mass**2)])
    both = np.min(arms, axis=0)
    counts = np.array([both, *arms, both])
    multiplier = 1 + (2 + KAPPA) / np.maximum(counts[:, 0], 1.01)
    return np.column_stack([counts, np.full(4, KAPPA), multiplier])


def raw_matrix(sums, labels):
    # Centered outer products, with no pair differences or library covariance calls.
    out = np.zeros((3, 3))
    for label in set(labels):
        block = sums[labels == label]
        size = len(block)
        centered = block - block.mean(axis=0)
        out += size / (size - 1) * (centered.T @ centered)
    return out / 400**2


def check(row, first, repeat):
    v = first["V"]
    ids, fit = fixture(v)
    fold = np.asarray(fit.split_plan.assignments[0])
    labels = fold[::10]
    if (not np.array_equal(ids, np.repeat(np.arange(40), 10))
            or not np.array_equal(fold, np.repeat(labels, 10))
            or not np.array_equal(np.bincount(labels), np.full(v, 40 // v))):
        raise ValueError("unexpected clusters or folds")
    d = np.array([1., -1.])
    diff = fit.contrast(lambda x: x[0] - x[1], list(KEYS[1:3]), gradient=lambda x: d.copy())
    est = [fit[k] for k in KEYS[:3]] + [diff]
    ic = np.column_stack([e.influence_curve for e in est])
    sums = np.array([[fsum(col) for col in ic[ids == j, :3].T] for j in range(40)])
    raw = raw_matrix(sums, labels)
    old = raw_matrix(sums, np.zeros(40, dtype=int))
    expected = leverage(fit, ids)
    actual = np.array([[e.leverage.factor_count, e.leverage.label_count, e.leverage.allowance,
                        e.leverage.multiplier] for e in est])
    m = expected[:, 3]
    scale = np.sqrt(np.outer(m[:3], m[:3]))
    matrix = scale * raw
    delta = float(m[3] * (d @ raw[1:, 1:] @ d))
    joint = np.asarray(fit.covariance(list(KEYS[:3])))
    means = np.asarray(fit.covariance(list(KEYS[1:3])))
    manual = float(d @ means @ d)
    zero = np.array([1., -1., 1.])
    variances = [float(e.variance) for e in est]
    row.update(order=KEYS, fields=["cluster_count", "row_count", "allowance", "multiplier"],
               expected=expected.tolist(), observed=actual.tolist(), raw=raw.tolist(),
               matrix_expected=matrix.tolist(), matrix_observed=joint.tolist(),
               variances=variances, contrast_expected=delta, means_covariance=means.tolist(),
               manual_difference=manual, manual_over_contrast=manual / variances[3],
               manual_matches_contrast=close(manual, variances[3]),
               identity_raw=float(zero @ raw @ zero), identity_joint=float(zero @ joint @ zero),
               global_corrected_ate=float(m[0] * old[0, 0]),
               global_corrected_contrast=float(m[3] * (d @ old[1:, 1:] @ d)))
    failures = {"full_matrix", "reported_vs_oracle", "contrast_vs_oracle"}
    row["checks"] = {
        "literal_repeat": same(repeat, first),
        "reproduces_discrepancy": (repeat["state"] == "discrepancy" and not repeat["warnings"]
                                   and all(repeat["controls"].values())
                                   and {k for k, ok in repeat["checks"].items() if not ok} == failures),
        "same_fit": (labels.tolist() == first["cluster_folds"] and close(sums, first["cluster_sums"])
                     and close([e.psi for e in est], [first["estimates"][k]["psi"] for k in KEYS])
                     and close(variances, [first["estimates"][k]["variance"] for k in KEYS])
                     and close(joint, first["covariance"])),
        "support": (all(e.supplies_inference for e in est)
                    and [e.support.label for e in est] == ["supported"] * 3 + ["experimental"]),
        "raw": close(raw, first["oracle"]) and close(old, first["global_old"]),
        "leverage": close(actual, expected) and all(bool(e.leverage.scales_variance) for e in est),
        "matrix": close(joint, matrix) and close(means, matrix[1:, 1:]),
        "diagonal": close(variances[:3], np.diag(matrix)) and close(np.diag(joint), variances[:3]),
        "contrast": close(variances[3], delta) and close(variances[0], delta),
        "identity": (close(est[0].psi, diff.psi) and close(ic[:, 0], ic[:, 1] - ic[:, 2])
                     and close(ic[:, 0], ic[:, 3]) and close(row["identity_raw"], 0)),
    }
    row["controls"] = {
        "global_ate": bool(abs(row["global_corrected_ate"] / matrix[0, 0] - 1) > .001),
        "global_difference": abs(row["global_corrected_contrast"] / delta - 1) > .001,
        "omit_scaling": bool(np.all(np.abs(np.diag(raw) / np.diag(matrix) - 1) > .001)),
        "omit_allowance": bool(np.all(np.abs((1 + 2 / expected[:, 0]) / m - 1) > .001)),
    }


def main():
    status = 0
    for first, repeat in zip(read("cluster-fold"), read("fold-repeat"), strict=True):
        row = {"V": first["V"], "frame_seed": 3, "fit_seed": 0}
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                check(row, first, repeat)
                row["state"] = ("hold" if caught or not all(row["controls"].values())
                                else "agreement" if all(row["checks"].values()) else "discrepancy")
                row["warnings"] = [f"{w.category.__name__}: {w.message}" for w in caught]
                payload = json.dumps(row, allow_nan=False)
            except Exception:
                traceback.print_exc()
                status = 1
                payload = json.dumps({"V": first["V"], "state": "hold_exception"})
        print(payload, flush=True)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
