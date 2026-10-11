"""Serial source-mutation proofs for X8, with hash-verified backup and restore.

Run from the X8 worktree root with its venv.  Each mutation edits one source file, runs the
named tests, and restores the file; the restored hash must equal the original.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
BACKUP = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x8_backup")
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")

MECH = "src/cleverly/fluctuation/mechanism.py"
REDUCED = "src/cleverly/estimators/reduced.py"
SUBMODEL = "src/cleverly/fluctuation/submodel.py"
TARGETING = "src/cleverly/estimators/targeting.py"
TMLE = "src/cleverly/estimators/tmle.py"
STRATA = "src/cleverly/estimators/_strata.py"

DR = "tests/unit/test_stratified_drtmle_exact.py"
MSMT = "tests/unit/test_stratified_msm_exact.py"
IPSI = "tests/unit/test_stratified_incremental_exact.py"
NC = "tests/unit/test_stratified_natural_course_exact.py"
REF = "tests/unit/test_refusals_before_the_nuisance_fit.py"
WB = "tests/unit/test_stratified_alternating_bit_identity.py"

ALL = [
    (
        "M1 armwise covariate: arm j reads the first width columns, not its stratum blocks",
        MECH,
        "                h[:, column : k * width : k],\n                weights,\n                bounds=bounds,",
        "                h[:, column * width : (column + 1) * width],\n                weights,\n                bounds=bounds,",
        [f"{DR}::test_each_stratum_is_its_subset_fit"],
    ),
    (
        "M2 stratified reduced column: the last stratum's model predicts every row",
        REDUCED,
        "        out[inside] = values[inside]",
        "        out[:] = values",
        [f"{DR}::test_each_stratum_is_its_subset_fit"],
    ),
    (
        "M3 stratify_columns drops the 1/P_n(S=s) scale",
        SUBMODEL,
        "        (codes == code).astype(float) / float(probability)\n        for code, probability in enumerate(probabilities)",
        "        (codes == code).astype(float)\n        for code, probability in enumerate(probabilities)",
        [IPSI, NC],
    ),
    (
        "M4 stratified projection: each stratum projects on every row",
        TARGETING,
        "    rows = [np.flatnonzero(strata == code) for code in range(data.n_strata)]",
        "    rows = [np.arange(strata.size) for code in range(data.n_strata)]",
        [f"{MSMT}::TestTheStratumCoefficients"],
    ),
    (
        "M5 joint natural course: no un-scaling of the stratum block",
        TMLE,
        "            covariate = Submodel(\n                unscale_block(targeting_submodel.observed[:, block], probability),",
        "            covariate = Submodel(\n                targeting_submodel.observed[:, block],",
        [f"{NC}::TestTheJointRoute"],
    ),
    (
        "M6 DR fold preflight ignores the stratum",
        STRATA,
        "            trainable = inside & (treatment == float(arm)) & observed",
        "            trainable = (treatment == float(arm)) & observed",
        [f"{REF}::TestEachRemainingStratifiedRefusal"],
    ),
    (
        "M7 companion strata are not mapped to the fit's codes",
        STRATA,
        "    return np.asarray(mapped[np.asarray(companion.strata)], dtype=np.int64)",
        "    return np.asarray(2 - np.asarray(companion.strata), dtype=np.int64)",
        [f"{DR}::TestTheStratifiedCompanionIsTheFit"],
    ),
    (
        "M8 missing-outcome observation score without its stratum blocks",
        TARGETING,
        "            columns = blocks.columns(z[:, [j]])\n            at_arm",
        "            columns = np.repeat(z[:, [j]], len(blocks.probabilities), axis=1)\n            at_arm",
        [f"{DR}::test_each_stratum_is_its_subset_fit", f"{DR}::test_every_block_of_every_equation_is_solved"],
    ),
    (
        "M9 the stratified mechanism alternation keeps the marginal tilt covariate (unstratified mechanism)",
        TMLE,
        "                return stratify_columns(\n                    mechanism_covariate(group, targeted, tilt), strata, probabilities\n                )",
        "                return mechanism_covariate(group, targeted, tilt)",
        [f"{IPSI}::TestTheStratumEquationsAreSolved"],
    ),
]
MUTATIONS = [m for m in ALL if m[0].split()[0] in sys.argv[1:]] or ALL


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
            tail = [line for line in run.stdout.splitlines() if "passed" in line or "failed" in line]
            failed = [line for line in run.stdout.splitlines() if line.startswith("FAILED")]
            verdict = "KILLED" if run.returncode != 0 else "SURVIVED"
            report.append(f"{label}: {verdict}; {failed[:1]} {tail[-1:]}")
        finally:
            shutil.copyfile(BACKUP / (Path(name).name + ".orig"), path)
            restored = digest(path)
            assert restored == originals[name], f"restore of {name} failed"
            report.append(f"    restored {name} sha256 {restored[:16]}")
        print(report[-2], flush=True)
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
