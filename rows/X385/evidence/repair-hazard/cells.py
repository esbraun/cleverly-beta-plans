from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
import warnings
from unittest.mock import patch
import numpy as np
from cleverly.longitudinal.hazard import HazardInputs
from tests.unit.test_positive_weight_nodes import test_hazard_reads_levels_only_at_positive_weight

boundary = HazardInputs.boundary_cells
for multi in (False, True):
    for cutoff in (2, 1, 0):
        seen = []
        def record(self, regimen, horizon, survival=None):
            cells = boundary(self, regimen, horizon, survival)
            assert (self.cells is not None and self.cells.ndim == 3) == multi
            assert all(np.all(self.weights[c.rows] > 0) for c in cells)
            seen.append(tuple(c.time for c in cells))
            return cells
        with warnings.catch_warnings(), patch.object(HazardInputs, "boundary_cells", record):
            warnings.simplefilter("ignore")
            test_hazard_reads_levels_only_at_positive_weight(multi, cutoff)
        print(multi, cutoff, seen)
        assert seen and all(bool(c) == (cutoff == 0) for c in seen)
print("PASS")
