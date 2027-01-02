from pathlib import Path
import subprocess, sys

for name, module, old, new in [
    (
        "leak into inference",
        "estimator",
        "key: fit if fit.regimen.label in policies else replace(fit, policy=())",
        "key: fit",
    ),
    (
        "unattached",
        "estimator",
        "    plans = tilted_plans(data, plans, mechanism)\n    fits, _ = run_gformula(",
        "    fits, _ = run_gformula(",
    ),
    (
        "tilted divisor",
        "gformula",
        "    unbounded, bounded = mechanism.cumulative_with_unbounded(data, plan, g_bounds)",
        "    unbounded = bounded = numerator",
    ),
    (
        "wrong visit",
        "regimen",
        "policy[time - 1] = tilted_density_binary(g[:, 1]",
        "policy[time - 2] = tilted_density_binary(g[:, 1]",
    ),
]:
    path = Path(f"src/cleverly/longitudinal/{module}.py")
    before = path.read_text()
    assert before.count(old) == 1
    print(name, flush=True)
    try:
        path.write_text(before.replace(old, new))
        rc = subprocess.call(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "-n",
                "0",
                "tests/unit/test_gformula_policy_tilt.py",
                "-k",
                "contrast_bound" if name == "leak into inference" else "tilt_only",
                "--tb=short",
            ]
        )
        assert rc == 1
    finally:
        path.write_text(before)
