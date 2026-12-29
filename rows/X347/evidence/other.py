"""Additional hazard arms, including registered comparison fits."""

import importlib as I
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from counts import check


def primary(p, tags=None):
    rows = pd.read_csv(Path(p.STUDY.artifacts) / "summary.csv")
    for tag, g in rows.groupby("scenario"):
        assert int(g.replicates.max()) == p.STUDY.replicates
        assert int(g.n.max()) == p.STUDY.scenario_n.get(tag, p.STUDY.n)
        if tags and tag not in tags:
            continue
        for i in range(int(g.replicates.max())):
            yield p.draw_scenario(tag, int(g.n.max()), i)[0]


def samples(name):
    p = I.import_module("tests.studies." + name)
    if name == "continuous_time_longitudinal":
        for i in range(p.PAIRED_REPLICATES):
            yield p.panel(p.draw_scenario("day_cf", p.PRIMARY_N, i)[0])
    elif name == "boundary_node_ltmle":
        from tests.studies import boundary_node_properties as b

        for cell in p.CELLS:
            if cell.hazard:
                for i in range(b.PROPERTY_REPLICATES):
                    yield b._draw((cell.name, i))
    elif name == "survival_ctmle":
        from tests.studies import survival_ctmle_properties as q

        yield from primary(p)
        for label in p.REPORTED_SCENARIOS:
            for i in range(p.REPORTED_REPLICATES):
                yield p.draw_from_seed(
                    label, p.SCENARIOS[label][3], q.reported_seed(label, i)
                )[0]
    elif name == "survival_dr_tmle":
        yield from primary(p)
    elif name == "longitudinal_calibration":
        from tests.studies import longitudinal_calibration_properties as q

        yield from primary(p)
        for key in q.payloads():
            if p.CELLS[key[0]].fit == "ltmle":
                yield q._draw(key).frame
    elif name == "cumulative_bound_omission":
        from tests.studies import cumulative_bound_omission_properties as q

        for key in q.payloads():
            if p.CELLS[key[0]].law == "hazard":
                yield q._draw(key)
    elif name == "eliminated_competing_events":
        from tests.studies import eliminated_competing_events_properties as q

        yield from primary(p, [p.HAZARD_HB])
        for key in q._keys(None):
            if (
                q.ROBUSTNESS_CELLS[key[1]][0]
                if key[0] == q.ROBUSTNESS
                else q.CALIBRATION_CELLS[key[1]][1]
            ) == p.HAZARD_HB:
                yield q._draw(key)
    elif name == "canonical_option_stopping_ltmle":
        from tests.studies import option_stopping_ltmle_properties as q

        yield from primary(p, ["L4"])
        for key in q._payloads(None):
            if key[0][0] == "L4":
                yield q._draw(key)[0]


if __name__ == "__main__":
    for name in sys.argv[1:] or [
        "boundary_node_ltmle",
        "cumulative_bound_omission",
        "eliminated_competing_events",
        "survival_ctmle",
        "survival_dr_tmle",
        "canonical_option_stopping_ltmle",
        "longitudinal_calibration",
        "continuous_time_longitudinal",
    ]:
        stats = Counter()
        for d in samples(name):
            stats.update(check(name, "static", d))
            stats["n"] += 1
        print(name, stats, flush=True)
