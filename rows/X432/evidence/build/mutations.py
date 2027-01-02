"""From the library root, restore each individual mutant even on failure."""

import subprocess, sys
from pathlib import Path

D = "learners/density_ratio.py"
P = "interventions/policy.py"
S = "longitudinal/sequential.py"
N = "estimators/_nuisance.py"
for file, old, new, case in [
    (D, "train = keep[eligible[keep]]", "train = keep", "classifier or retention"),
    (
        D,
        "_Fitted(model, fold, train, retained)",
        "_Fitted(model, fold, keep, retained)",
        "retention",
    ),
    (D, "active = np.tile(eligible[keep], len(stacked))", "active = slice(None)", "retention"),
    (
        P,
        "columns[-1][contributing], a[contributing]",
        "columns[-1][everyone], a[everyone]",
        "excursions",
    ),
    (
        P,
        "check_declared_atoms(a, contributing",
        "check_declared_atoms(a, everyone",
        "preflight and False",
    ),
    (
        P,
        "everyone = data.weights > 0\n    if all",
        "everyone = np.ones(data.n,dtype=bool)\n    if all",
        "preflight and True",
    ),
    (
        S,
        'if data.node_kind(time) != "categorical":\n            at_risk = positive_rows',
        'if ratio == "density":\n            at_risk = positive_rows',
        "mass and (5-True-True or 5-False-True)",
    ),
    (
        N,
        "positive_rows(data.weights, rows_all),\n                data.dose_atoms,\n                folds,\n                node=data.treatment_name,",
        "rows_all,\n                data.dose_atoms,\n                folds,\n                node=data.treatment_name,",
        "mass and 5-False-False",
    ),
]:
    if len(sys.argv) > 1 and "preflight" not in case:
        continue
    path = Path("src/cleverly") / file
    orig = path.read_text()
    assert old in orig, old
    try:
        path.write_text(orig.replace(old, new, 1))
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "--tb=no",
                "tests/unit/test_policy_weight_range.py",
                "-k",
                case,
            ],
            text=True,
            capture_output=True,
        )
        print(file, old.splitlines()[0], case, flush=True)
        print(
            *[l for l in result.stdout.splitlines() if l.startswith("FAILED") or " failed" in l],
            sep="\n",
            flush=True,
        )
        if result.returncode != 1:
            print("unexpected", result.returncode, flush=True)
    finally:
        path.write_text(orig)
        assert path.read_text() == orig
