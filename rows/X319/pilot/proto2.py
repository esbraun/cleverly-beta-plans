"""X319 prototype: the leverage correction and the design df of projection coefficients."""
import numpy as np
from scipy import stats
import cleverly.targets.base as tb
from cleverly.inference.influence import _raw_predictions
from cleverly.inference.cluster import deciding_clusters_df, influence_variance
from cleverly.msm import link_for, solve_projection
CAP = {}
_em, _msm = tb.effect_modification_coefficients, tb.msm_coefficients
def em(outcome, targeted, submodel, model, weights, scaler, observed=None, corrections=None):
    out = _em(outcome, targeted, submodel, model, weights, scaler, observed, corrections)
    P = _raw_predictions(targeted, model.arms, scaler); fit = model.project(P, weights); phi = model.design
    t, r = model.arms.index(model.pair[0]), model.arms.index(model.pair[1])
    w = np.asarray(weights, float); lin = phi @ fit.beta
    if model.scale == "difference":
        s, pull = P[:, t]-P[:, r]-lin, np.ones(len(w)); sign = 1.
    else:
        e = 1/(1+np.exp(-lin)); s, pull = (P[:, t]+P[:, r])*e-P[:, t], (P[:, t]+P[:, r])*e*(1-e); sign = -1.
    CAP.clear(); CAP.update(binary=set(np.unique(outcome)) <= {0., 1.}, H=np.asarray(submodel.observed), res=scaler.unscale_influence(outcome-targeted.observed),
        q=np.asarray(targeted.observed), w=w, U2=phi[:, None, :], D2=(phi*pull[:, None])[:, None, :], s=s[:, None], J=fit.jacobian, sign=sign,
        names=[f"{a}" for a in model.terms])
    return out
def msm(outcome, targeted, submodel, design, model_weights, weights, scaler, observed=None, link="identity", **k):
    out = _msm(outcome, targeted, submodel, design, model_weights, weights, scaler, observed, link, **k)
    P = _raw_predictions(targeted, targeted.levels, scaler); fit = solve_projection(design, model_weights, P, weights, link)
    eta = np.einsum("ijp,p->ij", design, fit.beta); L = link_for(link); m = L.inverse(eta); d = 1. if L.is_identity else (m*(1-m) if link == "logit" else m)
    U = np.asarray(design)*np.asarray(model_weights)[:, :, None]
    CAP.clear(); CAP.update(binary=set(np.unique(outcome)) <= {0., 1.}, H=np.asarray(submodel.observed), res=scaler.unscale_influence(outcome-targeted.observed), q=np.asarray(targeted.observed),
        w=np.asarray(weights, float), U2=U, D2=np.asarray(design)*(d*np.ones(m.shape))[:, :, None], s=P-m, J=fit.jacobian, sign=1.)
    return out
tb.effect_modification_coefficients, tb.msm_coefficients = em, msm

def _spd(M, power, top=None):
    e, Q = np.linalg.eigh(M); top = e.max(-1, keepdims=True) if top is None else top; ok = e > 1e-10*np.maximum(top, 1e-300)
    f = np.where(ok, np.where(ok, e, 1.)**power, 0.); return (Q*f[..., None, :]) @ np.swapaxes(Q, -1, -2)
def correct(U, D, r, S, code, G):
    """U, D (n,R,q) score and pull designs (weights in U), r (n,R), S (R,R) or (n,R,R) working covariance.
    Returns plain and corrected unit scores (G,q) and the unit working variances (G,q,q)."""
    US = np.einsum("nrp,rs->nsp", U, S) if S.ndim == 2 else np.einsum("nrp,nrs->nsp", U, S)
    Vi = np.einsum("nsp,nsq->npq", US, U); Bi = np.einsum("nrp,nrq->npq", U, D); s = np.einsum("nrp,nr->np", U, r)
    def tot(x):
        out = np.zeros((G,)+x.shape[1:]); np.add.at(out, code, x); return out
    V, B, s = tot(Vi), tot(Bi), tot(s); BT = B.sum(0); BT = (BT+BT.T)/2
    C = np.linalg.cholesky(BT); W = np.linalg.inv(C)                         # whiten: total pull I
    Vw = W @ V @ W.T; L = W @ B @ W.T; x = s @ W.T; T = Vw.sum(0)
    VL = Vw @ np.swapaxes(L, 1, 2)
    Om = Vw - VL - np.swapaxes(VL, 1, 2) + L @ T @ np.swapaxes(L, 1, 2); Om = (Om+np.swapaxes(Om, 1, 2))/2
    top = np.linalg.eigvalsh(Vw)[:, -1:]; h, hi = _spd(Om, .5, top), _spd(Om, -.5, top)  # tolerance relative to V_g
    A = h @ _spd(hi @ Vw @ hi, .5) @ hi
    Z = _spd(np.eye(L.shape[-1])-L, -.5)
    return s, np.einsum("gpq,gq->gp", A, x) @ C.T, V, np.einsum("gpq,gq->gp", Z, x) @ C.T
def finish(pieces, Ji, n, cluster, extra=()):
    """pieces: (U, D, r, S, Map (p,q)); the estimate's curve is Ji Map score."""
    code = np.arange(n) if cluster is None else np.unique(cluster, return_inverse=True)[1]; G = code.max()+1
    plain = new = alt = 0.; done = []
    for U, D, r, S, M in pieces:
        if not np.any(S > 1e-20): continue
        a, b, V, z = correct(U, D, r, S, code, G); K = Ji @ M; plain = plain + a @ K.T; new = new + b @ K.T; alt = alt + z @ K.T; done.append((K, V))
    if len(extra):
        L = np.vstack([np.eye(Ji.shape[0]), np.atleast_2d(extra)]); plain, new, alt = plain @ L.T, new @ L.T, alt @ L.T; done = [(L @ K, V) for K, V in done]; CAP['cov'] = new.T @ new/n**2
        Gm = sum(np.einsum('ap,gpq,bq->gab', K[1:3], V, K[1:3]) for K, V in done); Oi = np.linalg.inv(np.linalg.cholesky(Gm.sum(0))); Gm = Oi @ Gm @ Oi.T  # tested terms, whitened
        tr = np.trace(Gm, axis1=1, axis2=2); CAP['eta'] = 6/np.sum(tr**2+np.einsum('gab,gab->g', Gm, Gm))
    out = []
    for j in range(plain.shape[1]):
        g = sum(np.einsum("p,gpq,q->g", K[j], V, K[j]) for K, V in done)
        f = np.sqrt(G/(G-1)) if False else 1.
        out.append(dict(plain=np.sqrt((plain[:, j]**2).sum())/n, se=np.sqrt((new[:, j]**2).sum())/n, alt=np.sqrt((alt[:, j]**2).sum())/n, d=deciding_clusters_df(g)))
    return out
def pooled(r, on, w):
    R = r.shape[1]; S = np.zeros((R, R))
    for a in range(R):
        for b in range(R):
            m = on[:, a] & on[:, b]
            if m.any(): S[a, b] = np.average(r[m, a]*r[m, b], weights=w[m])
    e, Q = np.linalg.eigh(S); return (Q*np.clip(e, 0, None)) @ Q.T
def spread(S, sd): return S[None]*sd[:, :, None]*sd[:, None, :]
def rule(cluster=None, extra=()):
    c = CAP; w = c["w"]; n = len(w)
    if "pieces" in c: return finish(c["pieces"], c["Ji"], n, cluster, extra)
    p = c["H"].shape[1]; I = np.eye(p)
    v = c["q"]*(1-c["q"]); v = v/v.mean(); r1 = c["res"][:, None]; s = c["s"]
    on = np.abs(c["H"]).sum(1) > 0
    sd = np.sqrt(np.clip(c["q"]*(1-c["q"]), 1e-12, None))[:, None] if c["binary"] else np.ones((n, 1))
    S1 = spread(pooled(r1/sd, on[:, None], w), sd)
    return finish([((w[:, None]*c["H"])[:, None, :], (v[:, None]*c["H"])[:, None, :], r1, S1, I),
        (w[:, None, None]*c["U2"], c["D2"], s, pooled(s, np.ones(s.shape, bool), w), I)], np.linalg.inv(c["J"]), n, cluster, extra)
# ---- longitudinal
import cleverly.longitudinal.msm as lm, cleverly.longitudinal.blip as lb
def node_pieces(steps, w, h, phi, scaler, M):
    out = []
    T = max(len(c) for c in steps)
    for t in range(T):
        cl = np.column_stack([c[t].clever for c in steps]); r = np.column_stack([scaler.unscale_influence(c[t].pseudo_outcome-c[t].targeted) for c in steps])
        q = np.column_stack([c[t].targeted for c in steps]); v = q*(1-q); v = v/v[cl > 0].mean(); r = np.where(cl > 0, r, 0.)
        out.append(((w[:, None]*h*cl)[:, :, None]*phi, v[:, :, None]*phi, r, pooled(r, cl > 0, w), M))
    return out
_inf = lm._influence
def infl(data, model, steps, scaler, projection, beta, tt):
    out = _inf(data, model, steps, scaler, projection, beta, tt); w = np.asarray(data.weights, float); p = model.design.shape[2]
    raw, _ = lm.cell_terms(data, steps, scaler); s = raw-model.fitted(beta); U = w[:, None, None]*model.weighted_design
    CAP.clear(); CAP.update(w=w, Ji=np.linalg.inv(projection.jacobian), pieces=node_pieces(steps, w, model.weights, model.design, scaler, np.eye(p))+[(U, model.design, s, pooled(s, np.ones(s.shape, bool), w), np.eye(p))])
    return out
lm._influence = infl
BL = {}
_rn = lb._read_node
def rn(node, data, rows, fit, phi, weight, kappa, prefix=None):
    out = _rn(node, data, rows, fit, phi, weight, kappa, prefix)
    m = fit.msm_fits[0]; p = node.p; labels = [c.label for c in m.model.cells]; ref = labels.index(str(node.reference)); lv = [labels.index(str(l)) for l in node.contrasts]
    assert len(lv) == 1 and prefix is None
    w = np.asarray(data.weights, float)[rows]; nn = data.n; raw, _ = lm.cell_terms(fit.data, [c.steps for c in m.fits], fit.scaler)
    M = np.hstack([-np.eye(p), 2*np.eye(p)])                                    # phi D_a - phi D_r from (sum, level) scores
    P = node_pieces([c.steps for c in m.fits], w, m.model.weights, m.model.design, fit.scaler, M)
    eff = raw[:, lv[0]]-raw[:, ref]; s = (eff-phi @ out.beta[:, 0])[:, None]; U = (w*weight)[:, None, None]*phi[:, None, :]
    P.append((U, phi[:, None, :], s, pooled(s, np.ones(s.shape, bool), w), np.eye(p)))
    BL[node.time] = (P, np.linalg.inv(out.gram), nn, rows); return out
lb._read_node = rn
def blip_rule(cluster=None):
    res = []
    for t in sorted(BL):
        P, Ji, nn, rows = BL[t]; k = len(P[0][0]); q = finish(P, Ji, k, None if cluster is None else cluster[rows])
        for x in q: x["plain"] *= k/nn; x["se"] *= k/nn; x["alt"] *= k/nn
        res += q
    return res

# ---- hazard walk: one piece, R = node x cause, model (multinomial) covariance
import cleverly.longitudinal.hazard as hz
_walk, _inf_h, _thm, _ob = hz.walk_curve, hz.influence, hz.target_hazard_msm, hz._observed
WK = {}
def walk(start, inputs, horizons, targets, **k):
    out = _walk(start, inputs, horizons, targets, **k); WK.update(state=out[0], inputs=inputs, hz=horizons, comb=k.get("combination")); return out
hz.walk_curve = walk
def thm(data, *a, **k):
    out = _thm(data, *a, **k); st, inp, H, cb = WK["state"], WK["inputs"], WK["hz"], WK["comb"]; n, T, J = inp.events.shape; w = np.asarray(inp.weights, float); p = cb.model.design.shape[2]
    base = _ob(st, inp); q = p*J; X = np.zeros((n, T*J, q))
    from dataclasses import replace
    for t in range(T):
        for j in range(J):
            r = np.zeros((n, T, J)); r[:, t, j] = inp.at_risk[:, t]
            hz._observed = lambda s0, i0, r=r: replace(base, residual=r, total=r.sum(-1))
            hz._WALK_BLOCK, old = 10**9, hz._WALK_BLOCK
            X[:, t*J+j] = np.moveaxis(cb.combine(hz._score_terms(st, inp, H)[0]), -1, 0).reshape(n, q)
            hz._WALK_BLOCK = old
    hz._observed = _ob; h = inp.at_observed(st.hazards); res = _ob(st, inp).residual.reshape(n, T*J); S = np.zeros((n, T*J, T*J))
    for t in range(T):
        P = h[:, t]*inp.at_risk[:, t][:, None]; S[:, t*J:(t+1)*J, t*J:(t+1)*J] = np.einsum("nj,jk->njk", P, np.eye(J))-P[:, :, None]*P[:, None, :]
    PCS = [(w[:, None, None]*X, np.einsum("nrs,nsq->nrq", S, X), res, S)]; Jb = np.zeros((q, q)); raw = 0
    chk = np.einsum("nrq,nr->nq", PCS[0][0], res); PC = [PCS[0]+(np.eye(q),)]
    for j, m in enumerate(out[1]):
        plug, pr = cb.project(st, inp, H, j); M = np.zeros((q, p)); M[j*p:(j+1)*p] = np.eye(p); Jb[j*p:(j+1)*p, j*p:(j+1)*p] = pr.jacobian
        eta = np.einsum("ncp,p->nc", cb.model.design, pr.beta); mu = cb.model.fitted(pr.beta); d = {"identity": np.ones_like(mu), "logit": mu*(1-mu), "log": mu}[str(cb.model.link)]
        s = plug-mu; PC.append((w[:, None, None]*cb.model.weighted_design, d[:, :, None]*cb.model.design, s, pooled(s, np.ones(s.shape, bool), w), M))
    CAP.clear(); CAP.update(w=w, Ji=np.linalg.inv(Jb), pieces=PC, solved=np.abs(chk.sum(0)).max()/np.sqrt((chk**2).sum(0)).max(),
        curve=np.concatenate([m.influence_curves for m in out[1]], 1) if out[1][0].influence_curves.shape[0] == n else None)
    return out
import cleverly.longitudinal.estimator as le
for mod in (hz, le):
    if hasattr(mod, "target_hazard_msm"): setattr(mod, "target_hazard_msm", thm)
