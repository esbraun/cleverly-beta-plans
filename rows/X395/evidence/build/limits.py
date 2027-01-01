"""Run from either library worktree with that worktree on PYTHONPATH."""

from pathlib import Path
import sys
import warnings
import cleverly
from cleverly.exceptions import CapabilityError
from cleverly.sensitivity import omitted_variable_bounds

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from reproduce import fit

warnings.simplefilter("ignore")
result = fit(2, targets=("ey", "rr", "or"))[2].single()
try:
    omitted_variable_bounds(result, estimand="rr", cf_y=0.0, cf_d=0.0)
except CapabilityError as exc:
    print(type(exc).__name__, str(exc))
