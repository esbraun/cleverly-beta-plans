"""X162 p09: plots and covariate balance on a mediation fit (P31; review 2 item 3).

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p09_plots.py``.
"""

from __future__ import annotations

import pathlib
import sys

import matplotlib

matplotlib.use("Agg")

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from p06_surface import L, attempt, frame  # noqa: E402

import cleverly  # noqa: E402
from cleverly import CausalStudy, InterventionalMediation, MediatedTreatment  # noqa: E402
from cleverly import plotting  # noqa: E402


def main() -> None:
    design = MediatedTreatment(outcome="Y", treatment="A", mediators=("M",),
                               adjustment=("W1", "W2"), intermediate_confounder="Z")
    r = CausalStudy(frame(), design=design).identify(InterventionalMediation()).estimate(**L)
    for name in ("forest", "overlap", "calibration", "curve", "balance", "weights"):
        fn = getattr(plotting, name)
        attempt(f"plotting.{name}", lambda fn=fn: type(fn(r)).__name__)
    attempt("cleverly.sensitivity.covariate_balance",
            lambda: type(cleverly.sensitivity.covariate_balance(r)).__name__)


if __name__ == "__main__":
    main()
