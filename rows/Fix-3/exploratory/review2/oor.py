import numpy as np, warnings
from cleverly.inference.delta import Transform, wald_ci
f=Transform.range_logit(0.0,1.0); g=Transform.range_logit(-1.0,1.0)
for psi in (0.5, 1-1e-12, 1-1e-17, 1.0, 1.02):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            c=f.forward(psi); s=1e-4*f.slope(psi) if 0<psi<1 else 1e-4*(1/(psi*(1-psi)) if psi not in (0,1) else np.inf)
            lo,hi=wald_ci(c,s,0.05); print(f"mean psi={psi!r}: f={c}, se_f={s}, interval=({f.inverse(lo)}, {f.inverse(hi)}), warnings={len(w)}")
        except Exception as e: print(f"mean psi={psi!r}: raises {type(e).__name__}: {e}")
