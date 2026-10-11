"""X20 post-run review probe: does grouping a replicate's folds by original unit fix
the cross-fitted bootstrap over-coverage?  Read-only; patches in-process only.

usage: python _x20_postrun_probe.py MODE R START   (MODE in {current, grouped})
"""

from __future__ import annotations

import json
import sys
import time
import warnings

import numpy as np

import cleverly
from cleverly.inference import bootstrap as boot_mod
from cleverly.learners.crossfit import random_partition
from cleverly.longitudinal import estimator as est_mod
from cleverly.longitudinal.estimator import LTMLE

assert "beta-x20" in cleverly.__file__, cleverly.__file__

from tests.studies.canonical_full_refit_bootstrap import (  # noqa: E402
    STUDY,
    fit_end_of_study,
    sample_end_of_study,
)
from tests.studies.evidence.seeds import stream_seed  # noqa: E402

MODE = sys.argv[1]
R = int(sys.argv[2])
START = int(sys.argv[3])
B = 200

_CURRENT: dict[str, np.ndarray | None] = {"index": None}

if MODE == "grouped":
    original_sample = boot_mod._BootstrapDesign.sample

    def sample(self, data, draw):  # type: ignore[no-untyped-def]
        index, _ = boot_mod._bootstrap_draw(
            data.n,
            self.cluster,
            np.random.default_rng(draw.sequence),
            None if self.members is None else list(self.members),
        )
        _CURRENT["index"] = index
        return original_sample(self, data, draw)

    boot_mod._BootstrapDesign.sample = sample  # type: ignore[method-assign]

    original_folds = LTMLE._folds

    def folds(self, data):  # type: ignore[no-untyped-def]
        index = _CURRENT["index"]
        if self.n_folds <= 1 or index is None or len(index) != data.n:
            return original_folds(self, data)
        codes = np.unique(index, return_inverse=True)[1].astype(np.int64)
        return random_partition(data.n, self.n_folds, cluster=codes, seed=int(self.random_state))

    LTMLE._folds = folds  # type: ignore[method-assign]

out = []
group = "boot_crossfit"
for replicate in range(START, START + R):
    t0 = time.time()
    seed = stream_seed(STUDY, "property_sample", group, replicate)
    fit_seed = stream_seed(STUDY, "fit_seed", group, replicate)
    frame = sample_end_of_study(1000, seed)
    _CURRENT["index"] = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = fit_end_of_study(frame, n_folds=5, random_state=fit_seed, n_bootstrap=B)
    row = {"replicate": replicate}
    for name, est in result.estimates.items():
        if est.bootstrap is None:
            continue
        lo, hi = est.bootstrap.ci
        row[name] = [float(est.psi), float(est.bootstrap.std_error), float(lo), float(hi)]
    row["seconds"] = time.time() - t0
    out.append(row)
    print(json.dumps(row), flush=True)
