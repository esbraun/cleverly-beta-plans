"""Static arms. Count full nodes even if the current code holds them."""

from collections import Counter

import numpy as np
from tests.studies import in_sample_design_width_longitudinal_properties as p
from tests.studies import outcome_floor_targeting_properties as q


def floor():
    for name, c in q.study.CELLS.items():
        if not isinstance(c.law, q.study.laws.Survival):
            continue
        stats = Counter()
        for i in range(c.kept):
            d = q._draw((name, i, c.kept, q.study.PROPERTY_SEED))
            a = d.a.values
            last = d[f"y{c.law.visits}"].values
            stats["full"] += int(any(last[a == arm].all() for arm in (0, 1)))
            early = d[f"y{min(c.law.horizons)}"].values
            stats["held"] += int(any(not early[a == arm].any() for arm in (0, 1)))
        print(name, c.kept, stats, flush=True)


def width():
    for name, c in p.law.DESIGNS.items():
        if not c.timed or c.model == "means":
            continue
        stats = Counter()
        for i in range(p.replicates_of(name)):
            d = p._draw((name, i, 0))
            masks = [np.ones(len(d), bool) for _ in range(2)]
            seen = np.zeros((2, 2 if c.outcome == "competing" else 1), bool)
            full = False
            for k in range(1, c.visits + 1):
                a = d["A1" if c.held else f"A{k}"].values
                y = d[f"Y{k}"].values
                if c.outcome == "competing":
                    y = y + 2 * d[f"D{k}"].values
                for arm, m in enumerate(masks):
                    m &= (a == arm) & np.isfinite(y)
                    for j in range(seen.shape[1]):
                        seen[arm, j] |= (m & (y == j + 1)).any()
                        if (
                            m.any()
                            and not (m & (y != j + 1)).any()
                            and seen[arm].sum() == 1
                        ):
                            full = True
            stats["full"] += int(full)
            stats["held"] += int(not seen.all())
        print(name, p.replicates_of(name), stats, flush=True)


if __name__ == "__main__":
    floor()
    width()
