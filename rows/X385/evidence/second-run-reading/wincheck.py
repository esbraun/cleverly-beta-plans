"""Import with pytest -p wincheck on Windows, including in each worker."""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.modules["fcntl"] = SimpleNamespace(flock=lambda *_: None, LOCK_EX=1, LOCK_NB=2)
import cleverly

assert (
    Path(cleverly.__file__).resolve()
    == Path(__file__).resolve().parents[5] / "tmle/src/cleverly/__init__.py"
)
