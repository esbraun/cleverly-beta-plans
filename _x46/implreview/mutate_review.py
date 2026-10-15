"""Reviewer mutation controls for X46 (run sequentially; backup + sha256 + restore)."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/claude/x46-review")
BACKUP = Path("/home/claude/cleverly-beta-plans/_x46/implreview/mut_backup")
PY = "/home/claude/cleverly-tmle/.venv/bin/python"
ENV = {"PYTHONPATH": f"{ROOT}/src:{ROOT}", "PATH": "/usr/bin:/bin"}

MUTATIONS = {
    "R1_incidence_total_se": (
        "src/cleverly/longitudinal/estimator.py",
        "                            combined.plugin_std_error,\n",
        "                            combined.plugin_std_error * 0.5,\n",
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
    "R2_summary_split_noise": (
        "src/cleverly/longitudinal/estimator.py",
        "                split_noise_lines(self.estimates, self.repeat_spread(), self.n_repeats, status)\n"
        "                if self.n_repeats > 1\n",
        "                split_noise_lines(self.estimates, self.repeat_spread(), self.n_repeats, status)\n"
        "                if self.n_repeats > 99\n",
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
    "R3_truncation_warning_draw0": (
        "src/cleverly/longitudinal/estimator.py",
        "        self._warn_on_truncation([repeat.fits for repeat in repeats])\n",
        "        self._warn_on_truncation([repeats[0].fits])\n",
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
    "P_M3_no_displacement": (
        "src/cleverly/inference/influence.py",
        "                variance + (point - median_point) ** 2\n",
        "                variance + 0.0 * (point - median_point) ** 2\n",
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
    "P_M7_draw0_critical": (
        "src/cleverly/inference/multiplier.py",
        "    critical = float(np.median(critical_values))\n",
        "    critical = float(critical_values[0])\n",
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
    "R5_report_draw0": (
        "src/cleverly/longitudinal/estimator.py",
        "            repeats[0].estimates\n            if not repeated\n",
        "            repeats[0].estimates\n            if True\n",
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
    "R4_narrow_band_seed": (
        "src/cleverly/study.py",
        "            random_state=result.config.multiplier_seed,\n",
        '            random_state=getattr(method, "runtime", Runtime()).random_state,\n',
        ["tests/unit/test_longitudinal_repeats.py"],
    ),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    BACKUP.mkdir(parents=True, exist_ok=True)
    selected = sys.argv[1:] or list(MUTATIONS)
    for name in selected:
        rel, old, new, tests = MUTATIONS[name]
        path = ROOT / rel
        original = sha(path)
        backup = BACKUP / (path.name + ".orig")
        shutil.copy2(path, backup)
        assert sha(backup) == original
        text = path.read_text()
        assert text.count(old) == 1, (name, text.count(old))
        try:
            path.write_text(text.replace(old, new))
            run = subprocess.run(
                [PY, "-m", "pytest", "-q", "-n", "3", "-p", "no:cacheprovider", "-x", *tests],
                cwd=ROOT,
                env=ENV,
                capture_output=True,
                text=True,
                timeout=1500,
            )
            tail = run.stdout.strip().splitlines()[-3:]
            print(f"{name}: exit {run.returncode} -> {'RED' if run.returncode else 'GREEN (blind)'}")
            for line in tail:
                print("   ", line)
        finally:
            shutil.copy2(backup, path)
            assert sha(path) == original, f"restore failed for {path}"
            print(f"   restored {rel} sha256 {original[:16]} verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
