"""X158-F6 fixed-input public replay. No truth, hit counts or new draws."""
import gzip
from importlib.metadata import version
from itertools import product
import json
from math import isclose
import os
from pathlib import Path
import platform
import subprocess
import sys
import warnings

import pandas as pd

import cleverly
from cleverly.estimators import DoseResponseTMLE
from cleverly.learners.density import bin_edges, default_density_bins


PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
SOURCE = "9cd9868c5b4e270359dd25323c74a84317434d9c"
BASE = Path(__file__).resolve().parents[2]
A1 = BASE.parent / "library-audit-2026-12-06/evidence/X158/studies/a1"
# law key, n, checkpoint width, main and confirmation seed starts, indices
CELLS = {
    "contrast": ("contrast", 2000, 10, 60000, 8240000, [7, 10, 12], [7, 12]),
    "a2": ("alarm-a-2000", 2000, 10, 20000, 8200000, [1, 2, 5, 6], [5]),
    "a4": ("alarm-a-4000", 4000, 5, 40000, 8220000, [1, 2, 5, 6], [5]),
}


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], text=True).strip()


def archived(stage, cell, i, total):
    key, n, width, first, fresh, primary, triggers = CELLS[cell]
    seed = (first if stage == "main" else fresh) + i
    target = primary if stage == "main" else triggers
    chunk, offset = divmod(i, width)
    path = BASE / f"runs/R-dose-{stage}/main/{cell}/{chunk:05d}.json.gz"
    with gzip.open(path, "rt") as f:
        saved = json.load(f)
    meta = saved["meta"]
    start = chunk * width
    identity = dict(stage=stage, cell=cell, chunk=chunk, start=start, stop=start+width,
                    R=total, primary=target, library=PIN, plans=SOURCE,
                    python=platform.python_version(), arch=platform.machine())
    assert all(meta[k] == v for k, v in identity.items()), path
    assert all(os.environ[k] == v == "1" for k, v in meta["threads"].items())
    assert all(version(k) == v for k, v in meta["packages"].items())
    assert len(saved["attempts"]) == width
    old = saved["attempts"][offset]
    assert (old["i"], old["seed"], old["fitseed"], old["state"]) == (i, seed, seed, "fit")
    return key, n, seed, target, old


def differences(expected, actual):
    return [k for k, v in expected.items() if not (
        isclose(v, actual[k], abs_tol=1e-10, rel_tol=1e-10)
        if k in {"psi", "se", "lo", "hi", "kish"} else actual[k] == v)]


def replay(law, stage, cell, i, total):
    key, n, seed, target, old = archived(stage, cell, i, total)
    declaration = law.CELLS[key]
    assert declaration.n == n
    data = declaration.sample(seed)
    edges = bin_edges(data["A"].to_numpy(), default_density_bins(n))
    if cell == "contrast":
        q, g = law.ContrastQ(), law.ContrastHazard(edges=edges)
        pairs = list(product((.4, .5, 1.), (.1, .25, .5, 4.5, 4.75, 4.9)))
    else:
        q, g = law.OracleQ(), law.OracleHazard(edges=edges, b=.6)
        pairs = list(product((.8, 1.2), (2.5, 3.5, 4., 4.25)))
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = DoseResponseTMLE(declaration.curve(), outcome_learner=q,
                                  treatment_learner=g, random_state=seed).fit(
            data, treatment="A", outcome="Y", covariates=declaration.covariates())
    emitted = [f"{w.category.__name__}: {w.message}" for w in seen]
    recorded = [f"{w.category}: {w.message}" for w in result.fit_warnings for _ in range(w.count)]
    table = result.to_frame().set_index(["bandwidth", "dose"])
    assert result.curve.support_floor == 60 and table.index.is_unique
    assert list(table.index) == pairs == [(p.bandwidth, p.dose) for p in result.pair_support]
    assert pairs == [(r["h"], r["d"]) for r in old["rows"]]
    rows, low, failures = [], [], []
    for j, (h, d) in enumerate(pairs):
        point = result.estimate(h, d)
        p, row, a = result.pair_support[j], table.loc[(h, d)], old["rows"][j]
        assert point.alpha == .05 and point.name == p.name == row.estimand
        expected = {k: a[k] for k in ("psi", "se", "kish", "window", "below", "capped",
                                       "label", "reason", "inference", "issued")}
        expected.update(lo=a["ci"][0], hi=a["ci"][1])
        lo, hi = point.ci
        actual = dict(psi=float(point.psi), se=float(point.std_error), lo=float(lo), hi=float(hi),
                      kish=float(p.kish), window=int(p.rows), below=bool(p.below_floor),
                      capped=int(p.capped_rows), label=point.support.label,
                      reason=point.support.reason, inference=point.inference,
                      issued=bool(point.supplies_inference))
        frame = dict(psi=row.psi, se=row.std_err, lo=row.ci_lower, hi=row.ci_upper, kish=row.kish,
                     window=row.rows, below=row.low_support, label=row.support)
        status = row.get("inference")
        frame["inference"] = "influence_curve" if pd.isna(status) else status
        below = min(p.kish, p.rows) < 60
        if below:
            low.append(p.name)
        rule = dict(issued=True, below=bool(below), label="experimental" if below else "supported",
                    inference="low_dose_support_plugin" if below else "influence_curve")
        bad = dict(archive=differences(expected, actual), rule=differences(rule, actual),
                   frame=differences(frame, actual))
        if row.support_limits != ";".join(point.support.limits):
            bad["frame"].append("limits")
        if below and row.get("support_reason") != point.support.reason:
            bad["frame"].append("reason")
        if any(bad.values()):
            failures.append([j, bad])
        rows.append(dict(j=j, h=h, dose=d, primary=j in target, name=p.name,
                         archived=expected, public=actual, limits=point.support.limits,
                         evidence=point.support.evidence))
    notes = ([f"{len(low)} pair(s) have a node Kish effective size, or a window row count, "
              "below 60; their intervals are labelled low_dose_support_plugin"] if low else [])
    wanted = ["DataWarning: " + note for note in notes]

    def warning_match(observed):
        return old["warnings"] == wanted == observed == recorded and list(result.warnings) == notes

    if not warning_match(emitted):
        failures.append("warnings")
    # Mutate only copies of public readings. Each check must reject its own change.
    x = rows[target[0]]["public"]
    controls = {
        "upper": differences(x, dict(x, hi=x["hi"]+.01)) == ["hi"],
        "label": differences(x, dict(x, label="experimental" if x["label"] == "supported"
                                     else "supported")) == ["label"],
        "warning": not warning_match(emitted[:-1] if emitted else ["DataWarning: planted"]),
    }
    return dict(stage=stage, cell=cell, n=n, i=i, seed=seed, primary=target, rows=rows,
                below_floor=low, expected_warnings=wanted, archived_warnings=old["warnings"],
                emitted=emitted, recorded=recorded, result_warnings=result.warnings,
                band=result.band.support.label, summary=str(result.summary()),
                controls=controls, failures=failures)


def main(root, plans):
    if not __debug__:
        raise RuntimeError("requires assertions")
    assert git(root, "rev-parse", "HEAD") == PIN and git(BASE, "rev-parse", "HEAD") == plans
    assert Path(cleverly.__file__).resolve() == root / "src/cleverly/__init__.py"
    assert git(A1, "hash-object", "--no-filters", "law.py") == "9471724237e5e48d7e1893014b8ebd7723ccfa11"
    sys.path[:0] = [str(A1), str(root)]
    import law
    assert Path(law.__file__).resolve() == A1 / "law.py"
    assert Path(law.L.__file__).resolve() == root / "tests/studies/dose_response_law.py"
    failures, count, pairs = [], 0, 0
    for stage, total in (("main", 4000), ("confirm", 16000)):
        for cell in CELLS:
            for i in (0, total//2, total-1):
                rec = replay(law, stage, cell, i, total)
                if rec["failures"] or not all(rec["controls"].values()):
                    failures.append((stage, cell, i))
                print(json.dumps(rec, allow_nan=False), flush=True)
                count += 1
                pairs += len(rec["rows"])
    print(json.dumps(dict(end=True, library=PIN, plans=plans, source=SOURCE, fits=count,
                          pairs=pairs, failures=failures)), flush=True)
    assert (count, pairs, failures) == (18, 204, [])


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
