from pathlib import Path
import subprocess
import sys

source = Path("src/cleverly/inference/influence.py")
original = source.read_text()
start = original.index("        if (", original.index("        rows = carrying_rows(curve)"))
end = original.index("        if self.covariance_rule", start)
guard = "            and self.variance >= np.finfo(float).tiny\n"
assert guard in original[start:end]
for mode, body, selector in [
    ("no shift", "", "tiny_spacing"),
    ("no guard", original[start:end].replace(guard, ""), "subnormal_level"),
    ("restored", original[start:end], "tiny_spacing or subnormal_level"),
]:
    print(mode, flush=True)
    try:
        source.write_text(original[:start]+body+original[end:])
        run = subprocess.run([sys.executable, "-m", "pytest", "-q", "--disable-warnings",
                              "tests/unit/test_level_bound.py", "-k", selector])
        assert run.returncode == int(mode != "restored")
    finally:
        source.write_text(original)
