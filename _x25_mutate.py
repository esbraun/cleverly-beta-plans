"""X25 source mutation proofs: one mutation at a time, restored and hash-checked after each.

Run from the X25 worktree root with its venv: python <this> [name ...]
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
assert ROOT.name == "cleverly-tmle-beta-x25", ROOT
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")
T = "tests/unit/test_clustered_cross_fitted_ltmle.py"

MUTATIONS = {
    "grouping dropped": (
        "src/cleverly/longitudinal/estimator.py",
        "            cluster=data.cluster,\n            seed=_fresh_seed()",
        "            cluster=None,\n            seed=_fresh_seed()",
        [f"{T}::TestTheFoldsKeepEveryClusterWhole"],
    ),
    "post-condition and grouping dropped": (
        "src/cleverly/longitudinal/estimator.py",
        [
            ("            cluster=data.cluster,\n            seed=_fresh_seed()",
             "            cluster=None,\n            seed=_fresh_seed()"),
            ("        check_integrity(folds, cluster=prepared.cluster)\n",
             "        pass\n"),
        ],
        None,
        [f"{T}::TestAHeldOutClusterIsUnseen::test_the_flip_of_a_cluster_mate_does_not_reach_the_prediction"],
    ),
    "inner groups None": (
        "src/cleverly/estimators/_nuisance.py",
        "        groups=None if groups is None else np.asarray(groups)[rows],",
        "        groups=None,",
        [f"{T}::TestTheInnerFoldsAreGrouped::test_every_fit_receives_the_codes_of_its_rows"],
    ),
    "row aggregation": (
        "src/cleverly/inference/cluster.py",
        "        return np.asarray(np.bincount(codes, weights=ic, minlength=n_clusters), dtype=float)",
        "        return np.asarray(ic, dtype=float)",
        [f"{T}::TestTheCurveIsClusterSummed::test_every_estimate_reads_the_cluster_sums"],
    ),
    "mean aggregation": (
        "src/cleverly/inference/cluster.py",
        "        return np.asarray(np.bincount(codes, weights=ic, minlength=n_clusters), dtype=float)",
        "        return np.asarray(np.bincount(codes, weights=ic, minlength=n_clusters) / np.bincount(codes, minlength=n_clusters), dtype=float)",
        [f"{T}::TestTheCurveIsClusterSummed::test_every_estimate_reads_the_cluster_sums"],
    ),
    "size term dropped": (
        "src/cleverly/longitudinal/sequential.py",
        "    influence = retained[0].targeted - psi\n",
        "    influence = retained[0].targeted - 0.0 * psi\n",
        [f"{T}::TestTheSizeTermIsCarried::test_the_variance_reads_the_centred_sums"],
    ),
    "df J - 1": (
        "src/cleverly/inference/cluster.py",
        "    return count - 2\n",
        "    return count - 1\n",
        [f"{T}::TestEveryTargetKind::test_every_reported_estimate"],
    ),
    "label count": (
        "src/cleverly/inference/cluster.py",
        "        keep = keep & (np.asarray(weights, dtype=float).reshape(-1) > 0.0)\n",
        "        keep = keep & (np.asarray(weights, dtype=float).reshape(-1) > -1.0)\n",
        [f"{T}::TestEveryTargetKind::test_every_reported_estimate"],
    ),
    "one bootstrap kind": (
        "src/cleverly/longitudinal/estimator.py",
        '        fit = "cluster_cross_fit" if folds.n_folds > 1 else "cluster"',
        '        fit = "cluster"',
        [f"{T}::TestTheClusteredCrossFitBootstrapIsADiagnostic::test_the_kinds_are_split"],
    ),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(name: str) -> dict[str, object]:
    spec = MUTATIONS[name]
    path = ROOT / spec[0]
    edits = spec[1] if isinstance(spec[1], list) else [(spec[1], spec[2])]
    tests = spec[3]
    original = path.read_bytes()
    before = digest(path)
    text = original.decode("utf-8")
    for old, new in edits:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))
    try:
        proc = subprocess.run(
            [PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
    finally:
        path.write_bytes(original)
    assert digest(path) == before, f"{name}: restore failed"
    tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else proc.stderr[-300:]
    failing = [line for line in proc.stdout.splitlines() if line.startswith("FAILED")]
    return {"mutation": name, "killed": proc.returncode != 0, "tail": tail, "failed": failing}


if __name__ == "__main__":
    names = sys.argv[1:] or list(MUTATIONS)
    results = [run(name) for name in names]
    for item in results:
        print(json.dumps(item))
    Path(__file__).with_name("_x25_mutations.json").write_text(json.dumps(results, indent=1))
