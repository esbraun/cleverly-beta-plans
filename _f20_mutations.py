"""Serial mutation proofs M1-M10 for F20, with hash-verified backup and restore.

Run from the F20 worktree root with its venv.  Each mutation edits one source file, runs the
named tests, and restores the file from the backup; the restored hash must equal the original.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
BACKUP = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_f20_backup")
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")

BUILTIN = "src/cleverly/targets/builtin.py"
INFLUENCE = "src/cleverly/inference/influence.py"
SUBMODEL = "src/cleverly/fluctuation/submodel.py"
BASE = "src/cleverly/targets/base.py"
TMLE = "src/cleverly/estimators/tmle.py"

GATEAUX = "tests/unit/test_influence_gateaux_attributable_mar.py"
STACK = "tests/unit/test_attributable_mar_stack.py"

MUTATIONS = [
    (
        "M1 drop the cross-covariance (par pairs D_obs with a shifted D_0)",
        BUILTIN,
        "            observed.influence_curve - intervention.influence_curve,\n            \"difference\",\n        )\n    ]\n\n\ndef _paf",
        "            observed.influence_curve - np.roll(intervention.influence_curve, 1),\n            \"difference\",\n        )\n    ]\n\n\ndef _paf",
        [f"{GATEAUX}::TestTheVarianceReadsTheCrossCovariance"],
    ),
    (
        "M2 sign flip D_obs + D_0",
        BUILTIN,
        "            observed.influence_curve - intervention.influence_curve,\n            \"difference\",\n        )\n    ]\n\n\ndef _paf",
        "            observed.influence_curve + intervention.influence_curve,\n            \"difference\",\n        )\n    ]\n\n\ndef _paf",
        [f"{GATEAUX}::TestTheJointFitIsTheStack::test_each_curve_is_the_gateaux_derivative"],
    ),
    (
        "M3 complete-case natural course",
        INFLUENCE,
        "    psi = float(np.average(prediction, weights=w))\n    residual = _residual(outcome, targeted, observed)\n    return ArmMean(psi, w * (submodel.observed[:, 0] * residual + prediction - psi))",
        "    obs = np.asarray(observed, dtype=bool)\n    y = np.nan_to_num(np.asarray(outcome, dtype=float))\n    psi = float(np.average(y[obs], weights=w[obs]))\n    return ArmMean(psi, w * obs * (y - psi))",
        [f"{GATEAUX}::TestTheJointFitIsTheStack"],
    ),
    (
        "M4 drop 1/pi in the natural course",
        INFLUENCE,
        "    return ArmMean(psi, w * (submodel.observed[:, 0] * residual + prediction - psi))",
        "    return ArmMean(psi, w * (residual + prediction - psi))",
        [f"{GATEAUX}::TestTheJointFitIsTheStack::test_each_curve_is_the_gateaux_derivative",
         f"{GATEAUX}::TestTheResponseScoreWitnesses::test_w1_the_natural_path_term_is_the_parent_term"],
    ),
    (
        "M5 drop 1/pi in the reference covariate",
        SUBMODEL,
        "    inverse = [1.0 / (g[:, j] * pi[:, j] * pz[:, j]) for j in range(k)]",
        "    inverse = [1.0 / (g[:, j] * pz[:, j]) for j in range(k)]",
        [f"{GATEAUX}::TestTheResponseScoreWitnesses::test_w2_the_reference_path_term_is_the_parent_term",
         f"{GATEAUX}::TestTheJointFitIsTheStack::test_each_curve_is_the_gateaux_derivative"],
    ),
    (
        "M6 PAF drops the psi_0 D_obs / psi_obs^2 term",
        BUILTIN,
        "        -intervention.influence_curve / observed.psi\n        + intervention.psi * observed.influence_curve / observed.psi**2",
        "        -intervention.influence_curve / observed.psi",
        [f"{GATEAUX}::TestTheJointFitIsTheStack::test_each_curve_is_the_gateaux_derivative"],
    ),
    (
        "M7 read psi_obs from the mean group's targeted regression at the realised arm",
        BASE,
        "            if self.natural_course is not None:\n                return self.natural_course",
        "            if self.natural_course is not None:\n                realised = np.asarray(self.targeted.observed, dtype=float)\n                w = np.asarray(self.weights, dtype=float)\n                psi = float(np.average(realised, weights=w))\n                return ArmMean(psi, w * (realised - psi))",
        [f"{STACK}::TestEachCoordinateIsTheShippedEstimator::test_the_joint_ey_obs_is_the_scalar_fit",
         f"{STACK}::TestEachCoordinateIsTheShippedEstimator::test_the_observed_mean_is_not_read_from_the_mean_group"],
    ),
    (
        "M8 reference mix-up: read the lowest arm instead of the declared reference",
        BUILTIN,
        "    observed = ctx.observed_mean\n    intervention = ctx.means[ctx.reference]\n    name = ctx.name_for(\"par\", ctx.reference)",
        "    observed = ctx.observed_mean\n    intervention = ctx.means[ctx.arms[0]]\n    name = ctx.name_for(\"par\", ctx.reference)",
        [f"{STACK}::TestEachCoordinateIsTheShippedEstimator::test_every_arm_mean_of_a_three_arm_fit_is_the_arm_only_fit"],
    ),
    (
        "M9 the joint natural-course iteration builds the mean-group targets too",
        TMLE,
        "                    data.observed,\n                )\n                continue\n",
        "                    data.observed,\n                )\n                late = self._estimates_for(\n                    data, targeted, group, submodel, fluctuation, requested, level, reference\n                )\n                estimates.update(late)\n                pooled_report.update(late)\n                continue\n",
        [f"{STACK}::TestEachCoordinateIsTheShippedEstimator::test_the_natural_course_iteration_builds_no_target",
         f"{STACK}::TestEachCoordinateIsTheShippedEstimator::test_the_joint_reference_mean_is_the_arm_only_fit"],
    ),
    (
        "M10 the stacked joint fit gives ey_obs the second-moment rule",
        TMLE,
        "                \"second_moment\" if group == \"natural_course\" and self.cross_fit else \"centered\"",
        "                \"second_moment\"\n                if (group == \"natural_course\" or natural_course is not None) and self.cross_fit\n                else \"centered\"",
        [f"{STACK}::TestTheStackedCovarianceRule"],
    ),
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    BACKUP.mkdir(exist_ok=True)
    originals = {}
    for name in {m[1] for m in MUTATIONS}:
        path = ROOT / name
        copy = BACKUP / (Path(name).name + ".orig")
        shutil.copyfile(path, copy)
        originals[name] = digest(path)
        assert digest(copy) == originals[name]
    report = []
    for label, name, old, new, tests in MUTATIONS:
        path = ROOT / name
        source = path.read_bytes().decode("utf-8")
        if source.count(old) != 1:
            report.append(f"{label}: ANCHOR NOT FOUND ({source.count(old)} matches)")
            continue
        path.write_bytes(source.replace(old, new).encode("utf-8"))
        try:
            run = subprocess.run(
                [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", *tests],
                capture_output=True,
                text=True,
                cwd=ROOT,
            )
            tail = [line for line in run.stdout.splitlines() if "passed" in line or "failed" in line or line.startswith("FAILED")]
            failed = [line for line in run.stdout.splitlines() if line.startswith("FAILED")]
            verdict = "KILLED" if run.returncode != 0 else "SURVIVED"
            report.append(f"{label}: {verdict}; {failed[:2]} {tail[-1:] if tail else run.stdout[-300:]}")
        finally:
            shutil.copyfile(BACKUP / (Path(name).name + ".orig"), path)
            restored = digest(path)
            assert restored == originals[name], f"restore of {name} failed"
            report.append(f"    restored {name} sha256 {restored[:16]}")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
