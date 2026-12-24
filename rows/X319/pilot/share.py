"""Working-variance share of the projection piece in each thin coefficient, study laws."""
import sys, numpy as np, proto2 as proto, laws2 as L
def sh(P, Ji, npj=1):
    v = []
    for U, D, r, S, M in P:
        K = Ji@M; US = np.einsum("nrp,jp->jnr", U, K); v.append(np.einsum("jnr,nrs,jns->j", US, S if S.ndim == 3 else np.broadcast_to(S, (len(U),)+S.shape), US))
    v = np.array(v); return v[-npj:].sum(0)/v.sum(0)
of = proto.finish
def fin(P, Ji, n, c, extra=()): G.append(sh(P, Ji, 2 if kind == "haz2" else 1)); return of(P, Ji, n, c, extra)
proto.finish = fin
for cell in sys.argv[1:]:
    kind, k, cl, b, w, f = L.CELLS[cell]; rng = np.random.default_rng(5); out = []
    for _ in range(6):
        G = []; d = L.longitudinal(rng, k, cl) if kind in ("lmsm", "blip") else L.survival(rng, k, kind == "haz2") if kind.startswith("haz") else L.point(rng, k, cl, b, w)
        L.fit(kind, d, cl, b, w, f); (proto.blip_rule if kind == "blip" else proto.rule)(d["id"].to_numpy() if cl else None); out.append(np.concatenate(G))
    print(cell, "median", np.round(np.median(out, 0), 3), "min", np.round(np.min(out, 0), 3))
