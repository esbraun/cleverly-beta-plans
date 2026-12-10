"""Shared helpers of the X167 probes (run from the cleverly-tmle clone root)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))

from tests.unit._joint_seam_support import REGIMENS, fit_kwargs, simulate  # noqa: E402

SMALL = {"d_model": 8, "n_heads": 2, "n_layers": 1, "d_ff": 16, "max_epochs": 3}

__all__ = ["REGIMENS", "SMALL", "fit_kwargs", "simulate"]
