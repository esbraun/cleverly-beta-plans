"""Apply each J2e mutation, run its tests, expect a failure, restore."""
import subprocess, sys, os, pathlib
ROOT = pathlib.Path("/tmp/claude-0/wt_j2e")
L = ROOT / "src/cleverly/longitudinal"
NEW = "tests/unit/test_hazard_clever_views.py"
MUT = [
 ("freeze_removed", "hazard.py", "base = frozen(np.where(inputs.at_risk, q[r]", "base = (np.where(inputs.at_risk, q[r]", [NEW + "::test_a_single_node_hazard_fit_shares_one_base_per_regimen"]),
 ("width_plus_one", "hazard.py", "clever = base[:, :t]", "clever = base[:, : t + 1]", [NEW + "::test_a_single_node_hazard_fit_shares_one_base_per_regimen"]),
 ("copy_per_record", "hazard.py", "clever = base[:, :t]", "clever = base[:, :t].copy()", [NEW + "::test_a_single_node_hazard_fit_shares_one_base_per_regimen"]),
 ("hazard_base_r0_single", "hazard.py", "        q = inputs.q_observed()\n    out: dict", "        q = inputs.q_observed()[[0] * len(plans)]\n    out: dict", ["tests/unit/test_hazard_survival_law.py", "tests/unit/test_hazard_mtp.py", "tests/unit/test_boundary_node_variance.py", NEW]),
 ("hazard_base_r0_multi", "hazard.py", "np.array(carried[r], dtype=float)", "np.array(carried[0], dtype=float)", ["tests/unit/test_hazard_time_varying_multinode.py", "tests/unit/test_hazard_multinode.py", NEW]),
 ("separable_unordered_key", "separable.py", None, None, [NEW + "::test_a_separable_fit_shares_a_base_per_level_pair_with_the_values_of_its_pair"]),
 ("drift_first_plan", "drift.py", "        base = frozen(np.where(view.at_risk & (view.arm > 0.0)[:, None], 1.0 / bounded, 0.0))", "        base = frozen(np.where(view.at_risk & (view.arm > 0.0)[:, None], 1.0 / bounded, 0.0)) if plan is plans[0] else base", [NEW + "::test_a_drift_fit_shares_one_base_per_arm_and_weights_only_its_arm"]),
 ("collaborative_plus_one", "collaborative.py", None, None, [NEW + "::test_a_collaborative_fit_holds_a_read_only_field_of_its_horizon"]),
]
env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), OMP_NUM_THREADS="1")
only = sys.argv[1:]
for name, f, old, new, tests in MUT:
    if only and name not in only: continue
    p = L / f; src = p.read_text()
    if name == "separable_unordered_key":
        mutated = src.replace("if target.levels not in bases", "if frozenset(target.levels) not in bases").replace("bases[target.levels]", "bases[frozenset(target.levels)]")
    elif name == "collaborative_plus_one":
        mutated = src.replace("inputs.at_risk[:, :horizon]", "inputs.at_risk[:, : horizon + 1]").replace("inputs.inverse_observed()[:, :horizon]", "inputs.inverse_observed()[:, : horizon + 1]")
    else:
        assert src.count(old) == 1, (name, src.count(old)); mutated = src.replace(old, new)
    assert mutated != src, name
    p.write_text(mutated)
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-n", "4", "-p", "no:cacheprovider", *tests], cwd=ROOT, env=env, capture_output=True, text=True, timeout=1800)
        lines = r.stdout.strip().splitlines() or ["?"]
        last = lines[-1] + " | " + "; ".join(l.split(" - ")[0].removeprefix("FAILED ") for l in lines if l.startswith("FAILED"))
        print(f"{name}: {'FAILS (caught)' if r.returncode != 0 else 'PASSES (NOT caught)'} | {last}", flush=True)
    finally:
        p.write_text(src)
