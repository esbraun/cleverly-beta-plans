"""Data-only masks for known streams, including the new stay regimen."""

import numpy as np
from streams import constant, frame_mask


def flag(slug, key, x, rows):
    if slug == "point-treatment-survival-policies":
        from tests.studies.canonical_point_survival_policies import DOSE_LAW

        f = x[key[0].index("mtp")][0]
        a = f.D.to_numpy()
        keep = a < max(DOSE_LAW.levels)
        for j in range(1, 6):
            y = f[f"Y{j}"].to_numpy()
            keep &= np.isfinite(y)
            if j == 5:
                return constant(y, keep, [a])
            keep &= y == 0
    f = x[0] if isinstance(x, tuple) else x
    if slug == "thin-node-supplement":
        from tests.studies.thin_node_supplement import CELLS, HORIZONS

        q = np.where(f.W.to_numpy() == 1, *CELLS[key[0]].share)
        a = f.A1.to_numpy()
        keep = np.where(a == 1, q, 1 - q) > 0
        for j in HORIZONS:
            keep &= f[f"A{j}"].to_numpy() == a
            y = f[f"Y{j}"].to_numpy()
            if constant(y, keep & np.isfinite(y), [a]):
                return True
        return False
    if slug == "riesz-regimen":
        from tests.studies.riesz_regimen_properties import law

        a, b, y, w, l = (f[k].to_numpy() for k in ("A1", "A2", "Y", "W", "L1"))
        d1, d2 = law.RULES["d"]
        return constant(y, (a == d1(w)) & (b == d2(w, l)) & np.isfinite(y), [a, b])
    if slug in ("longitudinal-repeated-outcome", "longitudinal-repeated-sdr"):
        for reverse in range(1 + int(rows[0]["family"] == "rule_necessity")):
            keep = (f.A1 == 1) & (f.C1 == 1)
            for t in (2, 3):
                keep &= (f[f"A{t}"] == ((f[f"Y{t - 1}"] > 0) ^ bool(reverse))) & (
                    f[f"C{t}"] == 1
                )
                if constant(
                    f[f"Y{t}"].to_numpy(),
                    keep.to_numpy(),
                    [f[f"A{j}"].to_numpy() for j in range(2, t + 1)],
                ):
                    return True
        return False
    return any(frame_mask(f, "long"))
