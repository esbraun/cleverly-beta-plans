import sys; sys.path.insert(0, "."); sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np, sdr_limits as S
from tests.studies import ltmle_repeated_law as L
def hc(t, kind):
    if kind == "y_only": return [f"Y{s}" for s in range(1, t)]
    return S.hcols(t, kind)
for kind in ("outcomes", "y_only", "baseline"):
    out = []
    for p, v in S.plans.items():
        carried = S.P["Y3"].to_numpy().astype(float)
        for t in (3, 2, 1):
            cols = hc(t, kind)
            if not cols:
                fol = L.followed_mask(S.P, v, t); carried = np.full(len(S.P), np.sum(S.w*fol*np.nan_to_num(carried))/np.sum(S.w*fol))
            else:
                carried = S.cm(carried, L.followed_mask(S.P, v, t), cols)
        out.append(f"{p} {(np.sum(S.w*carried)-S.truth[p])/(S.sd[p]/np.sqrt(2000)):+.2f}")
    print(kind, "plug-in gap SD@2000:", ", ".join(out))
