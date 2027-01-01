"""Read the ratio screens by the lines of README.md, section 3. Use: screen_read.py FILE..."""

import sys

import numpy as np
import pandas as pd

a = pd.concat([pd.read_csv(p, header=None) for p in sys.argv[1:]])


def share(x):
    return f"{int(x.sum())}/{len(x)} {x.mean():.3f}" if len(x) else "none"


for route, g in a.groupby(0):
    for kind, k in (("rr", 3), ("or", 10)):
        f = g[[1, *range(k, k + 7)]].copy()
        f.columns = ["thin", "hit", "why", "shown", "clean", "covers", "log", "se"]
        o, t, back = f[f.thin == 0], f[f.thin == 1], f[(f.hit > 0) & (f.shown == 1)]
        s = o[o.shown == 1]
        c = t[t.clean == 1]
        print(
            route,
            kind,
            "| ordinary",
            share(o.covers),
            f"SE/SD {s.se.mean() / s.log.std():.3f}",
            "| thin clean",
            share(c.covers),
            "| given back",
            share(back.covers),
            "| thin without a level",
            share(t[(t.hit == 0) & (t.shown == 1)].covers),
            "|",
            f[f.hit > 0].why.value_counts().to_dict(),
            "no fit",
            int((f.why == "no fit").sum()),
        )
