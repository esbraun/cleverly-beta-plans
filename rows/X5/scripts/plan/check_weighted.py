"""Plan rev 8, 2.3 steps 3, 4 and 7: the weighted per-block static tilts against the pooled ones.
On the finite law of A.1 (W 8 levels, seed 20261129, perturbation seed 7) for every single and
pairwise misspecification, and on law S (16 x 20 grid) for a few cells: the largest |TMLE limit -
truth| over blocks under each submodel, and, for the weighted submodel, the largest |P D_k| over
blocks at its targeted nuisances (its q, b and v scores, summed into D), which the TMLE must solve.
Usage (from this folder): check_weighted.py"""
import itertools, numpy as np, pop, disc
from pop import ex, lg, fl, gA, qz, Bobs


def pd_weighted(L, nu, blocks, pwrong):
    th, du, parts, Qts, Bts = pop.static_fit(L, nu, blocks, pwrong=pwrong, return_parts=True)
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    w, A, Z, p = L.widx, L.A, L.Z, L.p
    out = []
    for k, (ap, as_) in enumerate(blocks):
        Qt, Bt = Qts[k], Bts[k]
        Yt, V = parts[k]
        # targeted v: re-solve exactly as the fit did, to read V~ on every row
        col = (A == as_).astype(float)
        e = pop.tilt(lg(V[w, A]), col[:, None], Yt, p * col / fl(gA(G, as_))[w])[0]
        Vt = ex(lg(V[:, as_]) + e)
        ratio = (np.where(Z == 1, Qt[w, ap], 1 - Qt[w, ap]) / fl(R[np.arange(len(p)), ap, Z])) if L.hasZ else 1.0
        hy = (A == ap) * ratio * H[:, as_] / fl(H[:, ap]) / fl(gA(G, as_))[w]
        D = hy * (L.by - Bobs(L, Bt)) + col / fl(gA(G, as_))[w] * (Yt - Vt[w]) + Vt[w] - th[k]
        if L.hasZ:
            D = D + (A == ap) / fl(gA(G, ap))[w] * du[k][w] * (Z - Qt[w, ap])
        out.append(abs(np.sum(p * D)))
    return th, max(out)


disc.NW = 8
P, b = disc.tables(20261129)
L = disc.law_from(P, b)
blocks = [(1, 1), (1, 0), (0, 0)]
th0 = np.array([disc.theta_static(P, b, *k) for k in blocks])
wrong = disc.perturbed(L, 7)
key = {"g": "G", "q": "Q", "h": "H", "r": "R", "b": "B"}
cells = [()] + [(k,) for k in "gqhrbp"] + list(itertools.combinations("gqhrbp", 2))
print("finite law, W 8 levels: cell | pooled TMLE max|bias| | weighted TMLE max|bias| | weighted max|P_n D_k|")
for c in cells:
    nu = {k: v.copy() for k, v in L.truth.items()}
    for x in c:
        if x in key:
            nu[key[x]] = wrong[key[x]]
    pw_ = "p" in c
    pop.STATIC_TILT = "pooled"
    tp = np.max(np.abs(pop.static_fit(L, nu, blocks, pwrong=pw_) - th0))
    pop.STATIC_TILT = "weighted"
    thw, pd = pd_weighted(L, nu, blocks, pw_)
    print(f"  {'+'.join(c) or 'none':6s} | {tp:9.2e} | {np.max(np.abs(thw - th0)):9.2e} | {pd:9.2e}")
