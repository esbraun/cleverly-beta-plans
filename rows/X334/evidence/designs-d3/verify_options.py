"""Check the SE reading of existing MTP timing samples. Never draw a new key."""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import cleverly
from tests.studies.x334_fits import m, mp, cells, bare

print(cleverly.__file__)
src = Path(sys.argv[1])
out = Path(__file__).with_name("verified.csv")
seen = set(pd.read_csv(out).seed) if out.exists() else set()
for s in cells(m.STUDY.slug):
    if s.family not in {"policy_calibration", "policy_variance"} or s.label in mp.REPORTING_SETS:
        continue
    cfg = mp.config_of(s.family, s.label)
    for prefix in ("property-", "extension-property-"):
        path = src / (prefix + s.label + ".parquet")
        if not path.exists():
            continue
        for seed, b in pd.read_parquet(path).groupby("seed"):
            if seed in seen:
                continue
            assert len(seen) < 136
            row = b[b.name.str.endswith(("__ate__option", s.label + "__option"))].iloc[0]
            fit = cfg.fit(mp.draw_frame(s.family, s.label, s.n, int(seed)), mp.OPTION)
            e = fit[cfg.names[1]]
            np.testing.assert_allclose(e.psi, row.estimate, rtol=1e-7, atol=1e-10)
            se = bare(e).std_error
            np.testing.assert_allclose(e.std_error, row.se, rtol=1e-7, atol=1e-10)
            pd.DataFrame(
                [dict(label=s.label, seed=seed, stored=row.se, bare=se, flag=bool(e._flag))]
            ).to_csv(out, mode="a", header=not out.exists(), index=False, lineterminator="\n")
            seen.add(seed)
    print(s.label, len(seen), flush=True)
