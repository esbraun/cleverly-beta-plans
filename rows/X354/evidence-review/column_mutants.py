"""Do any other tests see a wrong count outside the three-arm law? Arguments: tree, scratch copy, extra test file or none."""
import os, shutil, subprocess, sys
W, d = sys.argv[1:3]; extra = sys.argv[3:]
C = "tests/studies/point_survival_common.py"; s = open(f"{W}/{C}").read()
M = {"necessity 7": ("return 3  # Both", "return 7  # Both"), "policy and hazard 47 to 48": ("return 8 * levels * 2**prefix - 1", "return 8 * levels * 2**prefix"),
     "arm-free policy": ("if columns == 2 + prefix:\n                return 8 * 2**prefix - 1", "if columns == 2 + prefix:\n                return 8 * 2**prefix"), "assignment 8": ("        return 7\n", "        return 8\n")}
T = extra or ["tests/unit/test_" + t + ".py" for t in ("point_survival_method_study", "point_survival_hazard_study", "point_survival_curve_study", "point_survival_policies_method_study", "point_survival_crossfit_method_study", "survival_node_bounds_design", "design_width_studies", "design_width_longitudinal", "restricted_mean_estimand", "support_reason_text")]
shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
for x in ("src", "tests", "docs", "pyproject.toml"): subprocess.run(["cp", "-al", f"{W}/{x}", d], check=True)
for n, (a, b) in [("CONTROL", ("", "")), *M.items()]:
    assert n == "CONTROL" or s.count(a) == 1
    os.remove(f"{d}/{C}"); open(f"{d}/{C}", "w").write(s.replace(a, b) if a else s)
    q = subprocess.run([sys.executable, "-m", "pytest", "-q", "-n", "3", "--dist", "loadgroup", "-p", "no:cacheprovider", "-W", "ignore", "--tb=no", "-rf", *T], cwd=d, env=dict(os.environ, PYTHONPATH=d + "/src", PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True)
    print(n, "|", [x[:140] for x in q.stdout.splitlines() if x.startswith("FAILED")][:4], "|", q.stdout.splitlines()[-1], flush=True)
