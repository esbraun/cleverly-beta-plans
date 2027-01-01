"""Read extracted CSVs. SE ratio error by empirical linearization."""

from pathlib import Path
import sys
import pandas as pd
import numpy as np

root = Path(sys.argv[1])


def read(files):
    return pd.concat(
        [pd.read_csv(p, header=None) for p in sorted(files)], ignore_index=True
    )


def count(x):
    return f"{int(x.sum())}/{len(x)}"


a = read(root.glob("ratio*.csv"))
for route, b in a.groupby(0):
    n = 2000 if route == "single" else 1000
    for t in range(2):
        assert sorted(b.loc[b[1] == t, 2]) == list(range(n))
    for m in range(1000, n + 1, 1000):
        for k in (3, 10):
            f = b.loc[b[2] < m, [1, *range(k, k + 7)]].copy()
            f.columns = "thin hit why shown clean cover log se".split()
            o = f[f.thin == 0]
            x = o[o.shown == 1]
            c = f[(f.thin == 1) & (f.clean == 1)]
            h = f[(f.hit > 0) & (f.shown == 1)]
            ratio = x.se.mean() / x.log.std()
            err = (
                ratio
                * (
                    x.se / x.se.mean()
                    - 0.5 * ((x.log - x.log.mean()) / x.log.std()) ** 2
                ).sem()
            )
            close = any(
                abs(v.mean() - line) <= v.sem()
                for v, line in [(o.cover, 0.925), (c.cover, 0.9), (h.cover, 0.9)]
            )
            extra = (
                close
                or len(c) < 100
                or min(abs(ratio - 0.93), abs(ratio - 1.07)) <= err
            )
            print(
                route,
                "rr" if k == 3 else "or",
                count(o.cover),
                f"{ratio:.5f} +/- {err:.5f}",
                count(c.cover),
                count(h.cover),
                extra,
            )
print(
    "unpaid or no fit",
    a.loc[a[4].isin(["unpaid", "no fit"]), [0, 1, 2, 4]].values.tolist(),
)
for prefix in sorted(
    {
        "-".join(p.stem.split("-")[:2])
        for p in root.glob("*.csv")
        if not p.name.startswith("ratio")
    }
):
    b = read(root.glob(prefix + "-*.csv"))
    for t, x in b.groupby(1):
        assert sorted(x[0]) == list(range(1000 if prefix.startswith("fresh") else 100))
        hits = pd.to_numeric(x[2], errors="coerce")
        g = np.select(
            [hits.isna(), x[4] == 0, hits == 0, hits == x[3]],
            ["failed", "loss", "none", "paid"],
            default="unpaid",
        )
        print(prefix, t, *(f"{k} {count(r[5])}" for k, r in x.groupby(g)))
