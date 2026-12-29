"""Count observation weights inside the two registered refit routes, by outer draw."""

import numpy as np
import pandas as pd
from tests.studies import replicate_weight_ltmle as s

cell = s.CELLS["L31"]
seen = np.zeros(94, dtype=int)
unsupported = np.zeros(94, dtype=int)
minimum = np.full(94, 2480)
for i in range(s.PROPERTY_REPLICATES):
    d = s.draw(cell, s.draw_seed(cell.name, i))
    assert (d.wt > 0).all()
    psu = d.psu.values
    if i == 0:
        groups, first = np.unique(psu, return_index=True)
        assert np.array_equal(groups, np.arange(62))
        st = d.st.values[first]
        keep = (
            np.column_stack((s.designs.brr(groups, st), s.designs.jkn(groups, st))) > 0
        )
    assert np.array_equal(st[psu], d.st.values)
    # Every unit follows either always or never at decision one. Decision two
    # also needs equality of A1 and A2. There is no censoring in this law.
    counts = np.stack(
        [
            np.bincount(psu[(d.A1.values == arm) & (d.A2.values == arm)], minlength=62)
            for arm in (0, 1)
        ]
    )
    positive = counts @ keep
    minimum = np.minimum(minimum, positive.min(axis=0))
    seen += (counts @ (~keep)).sum(axis=0) > 0
    unsupported += positive.min(axis=0) == 0
for name, k in [("BRR", slice(32)), ("JKn", slice(32, None))]:
    print(
        name,
        "zero at first",
        s.PROPERTY_REPLICATES,
        "zero at second (by column, min/max)",
        seen[k].min(),
        seen[k].max(),
        "unsupported refits",
        unsupported[k].sum(),
        "minimum positive followers",
        minimum[k].min(),
    )


results = pd.read_csv(s.STUDY.artifacts / "properties.csv").set_index("cell")
for arm in s.REFIT:
    row = results.loc[s.cell_name(cell.name, arm)]
    assert row.replicates == s.PROPERTY_REPLICATES
    print(
        arm,
        "G1",
        row.coverage_ci_lower,
        "floor",
        s.STUDY.margins.coverage_floor,
        "lower end with every zero-containing draw a miss",
        0.0,
    )
