import sys, io, contextlib; sys.path.insert(0, ".")
with contextlib.redirect_stdout(io.StringIO()):
    import sdr_limits as S
import numpy as np
for n in (2000, 12000):
    out = []
    for p, v in S.plans.items():
        s = S.sdr_limit(v, 3, ("baseline",) * 3, ("intercept",) * 3)
        out.append(f"{p} {(s - S.truth[p]) / (S.sd[p] / np.sqrt(n)):+.2f}")
    s = S.sdr_limit("always", 3, ("baseline",) * 3, ("intercept",) * 3) - S.sdr_limit("never", 3, ("baseline",) * 3, ("intercept",) * 3)
    tv = S.truth["always"] - S.truth["never"]
    out.append(f"aVn {(s - tv) / (S.sd['always_vs_never'] / np.sqrt(n)):+.2f}")
    print(f"both_wrong SDR (Q=W, g=intercept) h=3 gap SD@{n}:", ", ".join(out))
