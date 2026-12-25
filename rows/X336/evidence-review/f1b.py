"""Finding 1 on a projection: a modifier far from 0, whose curve points cancel two large terms."""
import numpy as np
from common import *  # noqa
def show(off, thin=THIN, kind="JK1", terms=("X",)):
    fr, rep = design(units(thin), kind)
    fr["X"] = fr["X"] + off if terms == ("X",) else fr["X"]
    if terms == ("V",): fr["V"] = fr["V"] + off
    for label, r in (("rep", rep), ("clu", None)):
        try:
            res = point(fr, r, terms=terms)
            e = [v for k, v in res.estimates.items() if "[" in k][-1]
            grid = {terms[0]: [off, off + 1.0]}
            p = res.effect_curve().predict(grid, interval=True)
            print(f"{terms[0]} off {off:7.0e} {label} slope {describe(e)[:78]}")
            for _, q in p.iterrows():
                print("      ", {k: (round(float(v), 5) if isinstance(v, float) else v) for k, v in q.items() if k in ("effect","estimate","std_err","ci_lower","ci_upper","df","reference_df","status","inference")})
        except Exception as x:
            print(off, label, type(x).__name__, str(x)[:200])
for t in ("X", "V"):
    for off in (0., 1e3, 1e4, 1e5, 3e5, 1e6, 3e6, 1e7, 1e8, 1e9):
        show(off, terms=(t,))
