"""Run from the library root on the repaired tree."""

from pathlib import Path
import subprocess
import sys

path = Path("src/cleverly/inference/influence.py")
source = path.read_text()
sparse = 'test_point_keeps_arm_correction("small", mp)'
remove = 'test_restored_correction("removed", True)'
cases = [
    ("leverage reset", "            leverage=None,\n", sparse),
    ("support reset", "            support=self._level_source.support,\n", sparse),
    (
        "private guard",
        "            or a.leverage is not None\n",
        "test_private_mean_leverage()",
    ),
    (
        "expected record",
        "            or self.leverage is not self._level_leverage\n",
        remove,
    ),
    (
        "scaling",
        "            or (self.leverage is not None and not self.leverage.scales_variance)\n",
        "test_unscaled_saved_correction()",
    ),
    (
        "variance",
        "            or self.variance\n            != a.variance * (self.leverage.multiplier if self.leverage is not None else 1.0)\n",
        'test_restored_correction("variance", False)',
    ),
]
for label, line, call in cases:
    assert source.count(line) == 1, label
    try:
        path.write_text(source.replace(line, ""))
        code = (
            "from tests.unit.test_level_mean import *\nwith pytest.MonkeyPatch.context() as mp:\n    "
            + call
        )
        p = subprocess.run(
            [sys.executable, "-B", "-Wignore", "-c", code],
            text=True,
            capture_output=True,
        )
        print(
            label, call, p.returncode, *p.stderr.splitlines()[-3:], sep="\n", flush=True
        )
        assert p.returncode and "AssertionError" in p.stderr
    finally:
        path.write_text(source)
    assert path.read_text() == source
print("6 isolated failures, source restored")
