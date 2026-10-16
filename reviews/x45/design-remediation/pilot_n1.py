"""Pilot of the n_draws = 1 positive cells (G2, G4): SE ratio, relative SD of the SE, MC share.

The ``mc_removed`` control is a reported cell and needs no pilot beyond the existing one, so this
fits only the one-history fit of each draw.  Draws come from the ``design_pilot`` stream of
``accounting_<law>`` and the simulation seeds from replicate ids offset by OFFSET.

Usage (from the cleverly checkout):
    PYTHONPATH=. python pilot_n1.py <replicates> <jobs>
"""
import sys
import time
import warnings
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed

OUT = Path(__file__).resolve().parent / "pilot"
OFFSET = 2_000_000
CHUNK = 50


def one(law: str, r: int) -> list[dict]:
    warnings.simplefilter("ignore")
    fit_set = f"accounting_{law.lower()}"
    frame = p.draw(law, s.CALIBRATION_N, stream_seed(p.STUDY, "design_pilot_n1", fit_set, r))
    wall = time.perf_counter()
    fit = s.fit(
        "nice",
        law,
        frame,
        seed=p.simulation_seed(fit_set, OFFSET + r),
        n_draws=s.N_DRAWS_ONE,
        static_only=law == "G2",
    )
    wall = time.perf_counter() - wall
    rows = []
    for key in s.MC_KEYS[law]:
        label = s.label_of(law, key)
        name, truth = p.TARGETS[label]
        estimate = fit[name]
        rows.append(
            dict(
                label=label,
                replicate=r,
                estimate=float(estimate.psi),
                std_error=float(estimate.std_error),
                truth=truth,
                covered=int(estimate.ci[0] <= truth <= estimate.ci[1]),
                mc_share=float(fit.simulation.monte_carlo_share[name]),
                wall_seconds=wall,
            )
        )
    return rows


if __name__ == "__main__":
    total, jobs = int(sys.argv[1]), int(sys.argv[2])
    OUT.mkdir(exist_ok=True)
    for law in s.MC_KEYS:
        for start in range(0, total, CHUNK):
            path = OUT / f"n1_{law.lower()}_{start:05d}.csv"
            if path.exists():
                continue
            t = time.perf_counter()
            res = Parallel(n_jobs=jobs)(
                delayed(one)(law, r) for r in range(start, min(start + CHUNK, total))
            )
            frame = pd.DataFrame([row for rows in res for row in rows])
            tmp = path.with_suffix(".tmp")
            frame.to_csv(tmp, index=False, float_format="%.17g")
            tmp.rename(path)
            print(law, start, round(time.perf_counter() - t, 1), flush=True)
