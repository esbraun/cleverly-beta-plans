"""Census of every registered dose-response cell at the preflight (X106 part D, prep).

For each cell the study's own fit function runs on replicate 0 of its declared law until
``DoseResponseTMLE._preflight_memory``; there the census records n, the bin count, the nodes,
the covariate columns, ``n_jobs`` and today's predicted bytes against the 4 GiB budget, plus
the dense pooled-hazard table of the density fit over all rows, and stops the fit.

Usage (cleverly-tmle worktree as cwd): PYTHONPATH=src python census_cells.py
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np

from cleverly.estimators import dose_response as dr
from cleverly.learners.density import bin_edges, default_density_bins


class Stop(Exception):
    pass


rows: list[dict[str, Any]] = []
current: dict[str, Any] = {}


def preflight(self, data, n_nodes):
    columns = data.covariates.shape[1] + 1
    copies = 1 if self.n_jobs == 1 else 1 + max(int(self.n_jobs), 1)
    needed = int(n_nodes) * data.n * 8 * (columns + 2) * copies
    n_bins = default_density_bins(data.n) if self.density_bins is None else self.density_bins
    edges = bin_edges(data.treatment, n_bins, name=data.treatment_name)
    b = edges.size - 1
    bins = np.clip(np.digitize(data.treatment, edges) - 1, 0, b - 1)
    records = int(np.sum(np.minimum(bins, b - 2) + 1))
    p = data.covariates.shape[1]
    rows.append(
        dict(
            current,
            n=int(data.n),
            core_bins=int(n_bins),
            bins=int(b),
            nodes=int(n_nodes),
            pairs=len(self.curve.pairs),
            covariates=int(p),
            n_jobs=int(self.n_jobs),
            cross_fit=bool(self.cross_fit),
            preflight_mib=needed / 2**20,
            budget_share=needed / dr.NODE_MEMORY_BUDGET,
            q_all_mib=int(n_nodes) * data.n * 8 / 2**20,
            dense_table_mib=records * (p + b - 1) * 8 / 2**20,
            records=records,
        )
    )
    raise Stop


dr.DoseResponseTMLE._preflight_memory = preflight


def run(label: str, call) -> None:
    current.clear()
    current["cell"] = label
    try:
        call()
    except Stop:
        return
    raise AssertionError(f"{label} reached no preflight")


from tests.studies import dose_response as study  # noqa: E402
from tests.studies import dose_response_npcausal as npc  # noqa: E402
from tests.studies import dose_response_properties as props  # noqa: E402

for scenario, spec in study.SCENARIOS.items():
    frame, _ = study.draw_scenario(scenario, spec.n, 0)
    run(f"dose-response/{scenario}", lambda f=frame, s=scenario: study.fit(f, s))

frame, _ = study.draw_scenario(study.BINARY, props.PROPERTY_N, 0)
run("dose-response properties/calibration", lambda: props.calibration_fit(frame))
run("dose-response properties/band", lambda: props.band_fit(frame))
for cell in props.ROBUSTNESS_CELLS:
    run(f"dose-response properties/{cell}", lambda c=cell: props.robustness_fit(frame, c))

frame, _ = npc.draw_scenario(npc.SCENARIO, npc.PRIMARY_N, 0)
run("dose-response-npcausal/primary", lambda: npc.fit_with_initials(frame))
run(
    "dose-response-npcausal/pilot-curve",
    lambda: npc.fit_with_initials(frame, curve=npc.PILOT_CURVE),
)

for row in rows:
    print(json.dumps(row))
