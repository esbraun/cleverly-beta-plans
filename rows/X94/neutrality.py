"""X94 cross-commit witness: hash default torch learners and three cross-fitted TMLE fits.

Usage (from a tree, with that tree's src first on PYTHONPATH):
    python neutrality.py run OUT.json --tree /path/to/tree
    python neutrality.py compare A.json B.json
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys

import numpy as np

SMALL = {"hidden": (16,), "max_epochs": 30, "patience": 5}


def sha(*arrays) -> str:
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(np.asarray(a, dtype=float))
        h.update(str(a.shape).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def reg(n=300, seed=0):
    r = np.random.default_rng(seed)
    x = r.uniform(-1, 1, size=(n, 3))
    return x, x[:, 0] * x[:, 1] + np.cos(np.pi * x[:, 2]) + 0.2 * r.normal(size=n)


def clf(n=300, seed=0, classes=2):
    r = np.random.default_rng(seed)
    x = r.uniform(-1, 1, size=(n, 3))
    s = x[:, 0] * x[:, 1] + 0.5 * x[:, 2] + 0.3 * r.normal(size=n)
    return x, np.digitize(s, np.quantile(s, np.linspace(0, 1, classes + 1)[1:-1]))


def zero_w(n=300):
    w = np.random.default_rng(5).uniform(0.0, 2.0, size=n)
    w[:30] = 0.0
    return w


def learner_hashes() -> dict[str, str]:
    from cleverly.learners.torch import TorchMLPClassifier, TorchMLPRegressor

    cases = {
        "regressor": (TorchMLPRegressor, reg(), None, {}),
        "binary": (TorchMLPClassifier, clf(), None, {}),
        "three_class": (TorchMLPClassifier, clf(classes=3), None, {}),
        "zero_weight": (TorchMLPRegressor, reg(), zero_w(), {}),
        "no_validation": (TorchMLPRegressor, reg(), None, {"validation_fraction": 0.0}),
        "relu": (TorchMLPClassifier, clf(), None, {"activation": "relu"}),
    }
    out = {}
    for name, (cls, (x, y), w, extra) in cases.items():
        for tag, kw in (("small", SMALL), ("default", {})):
            m = cls(**{**kw, "random_state": 3, **extra}).fit(x, y, sample_weight=w)
            p = m.predict_proba(x) if cls is TorchMLPClassifier else m.predict(x)
            out[f"{name}/{tag}"] = sha(p)
    return out


def tmle_hashes() -> dict[str, dict[str, str]]:
    from cleverly.datasets import make_linear_ate, make_nonlinear_bounded
    from cleverly.estimators import TMLE
    from cleverly.learners.torch import TorchMLPClassifier, TorchMLPRegressor

    def tm(seed, folds):
        return TMLE(
            outcome_learner=TorchMLPRegressor(**SMALL, random_state=seed),
            treatment_learner=TorchMLPClassifier(**SMALL, random_state=seed),
            q_bounds=(0.0, 1.0),
            n_folds=folds,
            random_state=seed,
        )

    out = {}
    for name, seed, folds, n in (("tmle_a", 0, 2, 200), ("tmle_b", 1, 3, 240), ("tmle_c", 2, 2, 300)):
        frame, _ = make_nonlinear_bounded(n=n, seed=seed)
        res = tm(seed, folds).fit(frame, outcome="Y", treatment="A").single()
        keys = sorted(res.estimates)
        est = [res.estimates[k] for k in keys]
        out[name] = {
            "keys": ",".join(keys),
            "estimates": sha([e.psi for e in est]),
            "ses": sha([e.std_error for e in est]),
            "influence_curves": sha(*[e.influence_curve for e in est]),
        }
    return out


def git(tree, *args):
    return subprocess.run(["git", "-C", tree, *args], capture_output=True, text=True, check=True).stdout


def run(out, tree):
    import cleverly

    meta = {
        "cleverly_file": str(cleverly.__file__),
        "commit": git(tree, "rev-parse", "HEAD").strip(),
        "diff_sha256": hashlib.sha256(git(tree, "diff", "HEAD").encode()).hexdigest(),
    }
    payload = {"meta": meta, "learners": learner_hashes(), "tmle": tmle_hashes()}
    with open(out, "w") as f:
        json.dump(payload, f, indent=1, sort_keys=True)
    print(json.dumps(meta))


def compare(a, b):
    A, B = (json.load(open(p)) for p in (a, b))
    ma, mb = A["meta"], B["meta"]
    if (ma["cleverly_file"], ma["commit"], ma["diff_sha256"]) == (
        mb["cleverly_file"], mb["commit"], mb["diff_sha256"]
    ):
        print("REFUSED: both sides name one tree, commit and diff")
        return 2
    bad = 0
    for sec in ("learners", "tmle"):
        for k in sorted(set(A[sec]) | set(B[sec])):
            if A[sec].get(k) != B[sec].get(k):
                bad += 1
                print(f"DIFF {sec}/{k}\n  A={A[sec].get(k)}\n  B={B[sec].get(k)}")
    n = len(A["learners"]) + sum(len(v) for v in A["tmle"].values())
    print(f"{'EQUAL' if not bad else 'DIFFERENT'}: {n} hashes compared, {bad} differ")
    print("A", ma)
    print("B", mb)
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[sys.argv.index("--tree") + 1])
    else:
        sys.exit(compare(sys.argv[2], sys.argv[3]))
