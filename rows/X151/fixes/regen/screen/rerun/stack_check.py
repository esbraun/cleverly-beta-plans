"""Print the interpreter, CPU and numerical stack, and refuse one that is not the lock's.

Usage: ``python stack_check.py CHECKOUT``. The interpreter must be 3.13, ``cleverly`` must come
from ``CHECKOUT/src``, and each package must be a version ``uv.lock`` holds.
"""

import platform
import sys
from importlib.metadata import version
from pathlib import Path

import cleverly
import tomllib

checkout = Path(sys.argv[1]).resolve()
lock = tomllib.loads((checkout / "uv.lock").read_text())["package"]
problems = []
if sys.version_info[:2] != (3, 13):
    problems.append(f"python {platform.python_version()} is not 3.13")
if not Path(cleverly.__file__).resolve().is_relative_to(checkout / "src"):
    problems.append(f"cleverly comes from {Path(cleverly.__file__).parent}")
print("python", platform.python_version())
cpu = Path("/proc/cpuinfo")
if cpu.exists():
    print("cpu", next((x.split(": ")[1] for x in cpu.read_text().splitlines() if "model name" in x), "?"))
for name in ("numpy", "scipy", "pandas", "scikit-learn", "joblib"):
    held = {p["version"] for p in lock if p["name"] == name}
    print(name, version(name))
    if version(name) not in held:
        problems.append(f"{name} {version(name)} is not in uv.lock ({sorted(held)})")
sys.exit("; ".join(problems) or 0)
