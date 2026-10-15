"""Run X46 mutation controls M1-M16 by source mutation, with backup, sha256 and restore."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/claude/cleverly-tmle")
BACKUP = Path("/home/claude/cleverly-beta-plans/_x46/impl/mut_backup")
T = "tests/unit/test_longitudinal_repeats.py::"
EST = "src/cleverly/longitudinal/estimator.py"
INF = "src/cleverly/inference/influence.py"
RES = "src/cleverly/inference/results.py"
MUL = "src/cleverly/inference/multiplier.py"
STU = "src/cleverly/study.py"

MUTATIONS = {
    "M1": (EST, [(
        "seeds = [_fresh_seed() if seed is None else int(seed) for seed in planned]",
        "seeds = [_fresh_seed() if planned[0] is None else int(planned[0]) for seed in planned]",
    )], ["test_every_draw_gets_its_own_split_and_seed", "test_variance_is_median_within_plus_displacement"]),
    "M2": (EST, [(
        "else median_estimates(with_precedent_status([r.estimates for r in repeats]))",
        "else (lambda m: {k: (replace(v, psi=m[k.split(' vs ')[0].replace('ate_regimen[', 'ey_regimen[') + ']'].psi - m['ey_regimen[' + k.split(' vs ')[1]].psi) if k.startswith('ate_regimen[') else v) for k, v in m.items()})(median_estimates(with_precedent_status([r.estimates for r in repeats])))",
    )], ["test_contrast_is_median_of_paired_draw_contrasts"]),
    "M3": (INF, [(
        "variance + (point - median_point) ** 2",
        "variance + 0.0 * (point - median_point) ** 2",
    )], ["test_variance_is_median_within_plus_displacement"]),
    "M4": (INF, [(
        """            points = np.asarray([part.log_psi for part in parts], dtype=float)
            median_point = float(np.median(points))
            log_psi = median_point
            psi = float(np.exp(median_point))""",
        """            points = np.asarray([part.psi for part in parts], dtype=float)
            median_point = float(np.median(points))
            log_psi = float(np.log(median_point))
            psi = median_point""",
    )], ["test_ratio_is_per_draw_on_the_log_scale"]),
    "M5": (EST, [(
        "learner_seed=seed if repeated else self.random_state,",
        "learner_seed=self.random_state,",
    )], ["test_every_draw_resolves_learners_at_its_seed"]),
    "M6": (INF, [(
        "        stamp = precedent_status(statuses)\n",
        "        stamp = per_repeat[0][name].inference\n",
    )], ["test_status_is_the_precedent_of_the_draws"]),
    "M7": (MUL, [(
        "    critical = float(np.median(critical_values))\n    return SimultaneousBands(\n        critical_value=critical,\n        bands=_band_endpoints(items, critical),",
        "    critical = float(critical_values[0])\n    return SimultaneousBands(\n        critical_value=critical,\n        bands=_band_endpoints(_checked_items(stamped[0]), critical),",
    )], ["test_band_uses_split_adjusted_se_and_median_critical_value"]),
    "M8": (EST, [(
        "        for index, (folds, _) in enumerate(draws, start=1):\n            try:\n                preflight_mechanism_support",
        "        for index, (folds, _) in enumerate(draws[:1], start=1):\n            try:\n                preflight_mechanism_support",
    ), (
        "        outcome_task = \"classification\" if prepared.family == \"binomial\" else \"regression\"\n        outcome_learner = resolve_learner(",
        "        preflight_mechanism_support(prepared, prepared.regimen_masks(prepared.treatment), folds)\n        outcome_task = \"classification\" if prepared.family == \"binomial\" else \"regression\"\n        outcome_learner = resolve_learner(",
    )], ["test_all_draws_preflight_before_any_learner"]),
    "M9": (EST, [(
        "        if len(replays) == 1:\n            estimates = replays[0].estimates",
        "        if True:\n            estimates = replays[0].estimates",
    )], ["test_truncation_curve_follows_every_draw"]),
    "M10": (STU, [(
        'if getattr(result, "n_repeats", 1) > 1:',
        "if False:",
    )], ["test_causal_study_band_under_repeats_uses_the_median_rule"]),
    "M11": (INF, [(
        """            points = np.asarray([part.inference_value for part in parts], dtype=float)
            median_point = float(np.median(points))
            psi = float(transform.inverse(median_point))""",
        """            points = np.asarray([part.psi for part in parts], dtype=float)
            median_point = float(np.median(points))
            psi = median_point""",
    )], ["test_transformed_contrast_combines_on_the_transform_scale"]),
    "M12": (EST, [(
        "value = (self if self.n_repeats == 1 else repeat.estimates)[level].psi",
        "value = self[level].psi",
    )], ["test_sdr_ratio_checks_every_draw"]),
    "M13": (RES, [(
        "    norms = np.array([float(np.linalg.eigvalsh(candidate)[-1]) for candidate in candidates])\n",
        "    return np.asarray(np.median(np.stack(candidates), axis=0), dtype=float)\n    norms = np.array([float(np.linalg.eigvalsh(candidate)[-1]) for candidate in candidates])\n",
    )], ["test_covariance_is_the_median_operator_norm_candidate", "test_elementwise_median_can_be_indefinite"]),
    "M14": (RES, [(
        "estimate_covariance(draw, chosen, cluster=cluster) + np.outer(offset, offset)",
        "estimate_covariance(draw, chosen, cluster=cluster) + 0.0 * np.outer(offset, offset)",
    )], ["test_covariance_is_the_median_operator_norm_candidate"]),
    "M15": (RES, [(
        "    if len(chosen) == 1:\n        parts = [draw[chosen[0]] for draw in stamped]",
        "    if False:\n        parts = [draw[chosen[0]] for draw in stamped]",
    )], ["test_one_name_covariance_is_the_reported_variance"]),
    "M16": (RES, [(
        "    stamped = with_precedent_status([{name: result} for result in results])\n",
        "    stamped = [{name: result} for result in results]\n",
    )], ["test_status_is_the_precedent_of_the_draws"]),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(label: str) -> str:
    rel, edits, tests = MUTATIONS[label]
    path = REPO / rel
    backup = BACKUP / f"{label}_{path.name}"
    shutil.copy2(path, backup)
    before = sha(path)
    assert sha(backup) == before
    text = path.read_text()
    for old, new in edits:
        if text.count(old) != 1:
            raise SystemExit(f"{label}: anchor found {text.count(old)} times: {old[:70]!r}")
        text = text.replace(old, new)
    path.write_text(text)
    try:
        lines = []
        for test in tests:
            proc = subprocess.run(
                [str(REPO / ".venv/bin/pytest"), "-q", "-p", "no:cacheprovider", "-x", T + test],
                cwd=REPO, capture_output=True, text=True, timeout=900,
            )
            tail = [l for l in proc.stdout.splitlines() if " passed" in l or " failed" in l or " error" in l]
            verdict = "RED" if proc.returncode != 0 else "green"
            errors = [l.strip()[:160] for l in proc.stdout.splitlines() if l.startswith("E ")][:2]
            lines.append(f"{test}: {verdict} ({tail[-1] if tail else proc.returncode}) {errors}")
    finally:
        shutil.copy2(backup, path)
        after = sha(path)
        if after != before:
            raise SystemExit(f"{label}: restore hash mismatch {after} != {before}")
    return f"{label} {rel} sha256 {before[:16]} restored-ok\n  " + "\n  ".join(lines)


if __name__ == "__main__":
    for label in sys.argv[1:] or list(MUTATIONS):
        print(run(label), flush=True)
