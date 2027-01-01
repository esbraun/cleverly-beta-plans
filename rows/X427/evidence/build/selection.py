"""Print replay callers and related tests. Pass the output to guarded.py."""
import re
from pathlib import Path

unit = Path("tests/unit")
related = (
    "test_arm_leverage*.py",
    "test_repeated_leverage.py",
    "test_replicate_weights.py",
    "test_*sensitivity*.py",
)
terms = re.compile(r"\b(retarget|_retarget_draw|_retarget_leverage|_leveraged|_retarget_config)\b")
modules = {p for p in Path("tests").rglob("test*.py") if terms.search(p.read_text())}
for pattern in related:
    modules.update(unit.glob(pattern))
# These three study checks are outside the caller set and use registered draws.
modules = {p for p in modules if not p.name.startswith("test_sensitivity_limit_")}
for path in sorted(map(str, modules)):
    print(path)
