"""Source mutations for the X46 remediation witnesses.

Each mutation: back up the file (sha256 recorded), apply one exact replacement, run the named
tests, restore, verify the sha256.  A mutation passes the control when every named test is RED.
Run from the repo root with the project venv.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/claude/cleverly-tmle")
BACKUP = Path("/home/claude/cleverly-beta-plans/_x46/rem_impl/mut_backup")
T = "tests/unit/test_longitudinal_repeats.py::"

MUTATIONS = [
    (
        "RM1 curve reads draw 1",
        "src/cleverly/longitudinal/estimator.py",
        "        for name, estimate in self.estimates.items():\n            label, cause, horizon = index_of[name]\n            # The plug-in bodies",
        "        for name, estimate in self.repeats[0].estimates.items():\n            label, cause, horizon = index_of[name]\n            # The plug-in bodies",
        [T + "test_repeated_outcome_curve_is_the_median_of_draws"],
    ),
    (
        "RM2 repeated outcome fits every draw on draw 1's folds",
        "src/cleverly/longitudinal/estimator.py",
        "                plans,\n                folds,\n                seed,\n",
        "                plans,\n                draws[0][0] if prepared.is_repeated else folds,\n                seed,\n",
        [T + "test_each_draw_reproduces_a_single_draw_fit[repeated]"],
    ),
    (
        "P_M7 band critical value of draw 1",
        "src/cleverly/inference/multiplier.py",
        "    critical = float(np.median(critical_values))",
        "    critical = float(critical_values[0])",
        [
            T + "test_band_uses_split_adjusted_se_and_median_critical_value[ltmle-4]",
            T + "test_band_uses_split_adjusted_se_and_median_critical_value[repeated-3]",
        ],
    ),
    (
        "R1 incidence_total SE halved",
        "src/cleverly/longitudinal/estimator.py",
        "                            combined.plugin_std_error,\n",
        "                            combined.plugin_std_error / 2,\n",
        [T + "test_incidence_total_applies_per_draw"],
    ),
    (
        "R2 split-noise lines suppressed",
        "src/cleverly/longitudinal/estimator.py",
        "                if self.n_repeats > 1\n                else []\n            ),\n            \"\",",
        "                if False\n                else []\n            ),\n            \"\",",
        [T + "test_readers_report_the_combined_estimates"],
    ),
    (
        "R3 truncation warning on draw 1 only",
        "src/cleverly/longitudinal/estimator.py",
        "        self._warn_on_truncation([repeat.fits for repeat in repeats])",
        "        self._warn_on_truncation([repeats[0].fits])",
        [T + "test_a_later_draw_truncation_reaches_the_warning_and_assess"],
    ),
    (
        "R4 CausalStudy band seeded from the runtime",
        "src/cleverly/study.py",
        "            random_state=result.config.multiplier_seed,\n            cluster=result.data.cluster,",
        "            random_state=getattr(method, \"runtime\", Runtime()).random_state,\n"
        "            cluster=result.data.cluster,",
        [T + "test_causal_study_band_without_a_seed_reads_the_recorded_multiplier_seed"],
    ),
    (
        "m1 support grade reads draw 1 only",
        "src/cleverly/assessment.py",
        "        shares = report.draw_max_share_truncated or (",
        "        shares = report.draw_max_share_truncated[:1] or (",
        [T + "test_a_later_draw_truncation_reaches_the_warning_and_assess"],
    ),
    (
        "m1 draw_converged reads draw 1 only",
        "src/cleverly/validation/longitudinal.py",
        "            for fits in draws\n        ),\n    )",
        "            for fits in draws[:1] * len(draws)\n        ),\n    )",
        [T + "test_converged_reads_every_draw"],
    ),
    (
        "S1 benchmark arm table on a longitudinal fit",
        "src/cleverly/sensitivity/_parameters.py",
        '    if result.assessment_family != "point":\n        return {}\n    data = result.data',
        "    data = result.data",
        [T + "test_sensitivity_benchmark_refuses_a_longitudinal_fit_by_capability"],
    ),
    (
        "REG1 registry without the is_repeated row",
        "tests/unit/test_longitudinal_repeats.py",
        '    "is_repeated": _witness("test_repeated_outcome_curve_is_the_median_of_draws"),\n',
        "",
        [T + "test_every_longitudinal_surface_has_a_repeat_witness[data declarations]"],
    ),
    (
        "REG2 registry without the repeated kind",
        "tests/unit/test_longitudinal_repeats.py",
        '    "repeated": "repeated",\n}',
        "}",
        [T + "test_every_longitudinal_surface_has_a_repeat_witness[data declarations]"],
    ),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    BACKUP.mkdir(parents=True, exist_ok=True)
    failures = 0
    for label, relative, old, new, tests in MUTATIONS:
        path = REPO / relative
        before = sha(path)
        backup = BACKUP / path.name
        shutil.copy2(path, backup)
        text = path.read_text()
        if text.count(old) != 1:
            print(f"{label}: SITE NOT UNIQUE ({text.count(old)})", flush=True)
            failures += 1
            continue
        path.write_text(text.replace(old, new, 1))
        try:
            reds = []
            for test in tests:
                run = subprocess.run(
                    [str(REPO / ".venv/bin/pytest"), "-q", "-p", "no:randomly", "-x", test],
                    cwd=REPO,
                    capture_output=True,
                    text=True,
                )
                tail = [line for line in run.stdout.splitlines() if line.strip()][-1:]
                reds.append(run.returncode != 0)
                print(f"{label}: {test.split('::')[1]} -> {'RED' if run.returncode else 'GREEN'} {tail}", flush=True)
            if not all(reds):
                failures += 1
        finally:
            shutil.copy2(backup, path)
            after = sha(path)
            assert after == before, f"{relative} not restored"
            print(f"{label}: restored {relative} sha256 {after[:16]} ok", flush=True)
    print(f"controls not red: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
