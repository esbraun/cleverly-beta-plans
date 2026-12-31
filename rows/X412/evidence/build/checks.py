"""Run from the selected library root with src and the root first on PYTHONPATH."""

import sys
from pathlib import Path

import cleverly
from tests.tiers import tier_of

root = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
print("Imported src/cleverly", flush=True)
task, *args = sys.argv[1:]
unit = Path("tests/unit")
if task == "static":
    files = sorted(str(p) for p in unit.glob("test_*.py") if tier_of(p) == "static")
elif task == "related":
    files = [
        str(unit / f"test_{name}.py")
        for name in (
            "causal_study",
            "study_protocol",
            "serialization",
            "result_frames",
            "summary_contract",
            "summary_coverage",
            "mediation_result",
            "longitudinal_summary",
            "continuous_longitudinal",
            "dose_response",
        )
    ]
elif task == "feature":
    files = ["tests/unit/test_interval_check.py"]
else:
    raise ValueError(task)
print(task, len(files), "modules", flush=True)
assert 0 < len(files) <= 150
assert all(Path(f).exists() for f in files)
import pytest

sys.exit(pytest.main(["-q", "--disable-warnings", "--tb=line", *args, *files]))
