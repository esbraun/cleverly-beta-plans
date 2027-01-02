"""Run from the library root with pytest on PATH."""
from pathlib import Path
import subprocess

root = Path("src/cleverly/estimators")
cases = [
    ("tmle", "if not data.has_arms or (not require_present", "if True or (not require_present", "test_needed_arm_weight"),
    ("tmle", 'return f"ey{int(arm)}" in stems', "return True", "test_unused_arm_weight"),
    ("drtmle", "self._check_drtmle(data, config.estimands)", "self._check_drtmle(data, self.estimands)", "test_narrow_arm_bootstrap"),
    ("tmle", "if data.strata is not None and self._uses_corrections(data):", "if False:", "test_fold_arm_weight"),
]
for module, old, new, test in cases:
    path = root / (module + ".py")
    original = path.read_text()
    assert old in original
    try:
        path.write_text(original.replace(old, new, 1))
        run = subprocess.run(["pytest", "-q", "tests/unit/test_drtmle_flexible.py", "-k", test, "--tb=short"], capture_output=True, text=True)
        print(test, run.returncode, flush=True)
        for line in run.stdout.splitlines():
            if line.startswith(("E  ", "FAILED ")) or " failed," in line:
                print(line[:220], flush=True)
        assert run.returncode == 1 and "FAILED " in run.stdout
    finally:
        path.write_text(original)
