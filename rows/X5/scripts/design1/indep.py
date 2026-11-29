"""Independent truths (Monte Carlo) and efficient SDs (own EIF on the grid, closed-form nuisances)."""
import numpy as np
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
rng = np.random.default_rng(99)
def mc_theta(m, ap, ast, n=3_000_000):
    w1, w2 = rng.uniform(-1,1,n), rng.uniform(-1,1,n); w3 = rng.binomial(1,.5,n).astype(float)
    zc = rng.binomial(1, m.q1(ast,w1,w3)).astype(float) if m.has_z else np.zeros(n)
    m1 = rng.binomial(1, m.m1_one(ast,zc,w2)).astype(float)
    m2 = m.m2_mean(ast,zc,m1,w1) + rng.normal(size=n)
    if m.has_z:
        qt = m.q1(ap,w1,w3)
        val = qt*m.b(ap,1.,m1,m2,w1,w2,w3) + (1-qt)*m.b(ap,0.,m1,m2,w1,w2,w3)
    else:
        val = m.b(ap,0.,m1,m2,w1,w2,w3)
    return val.mean(), val.std()/np.sqrt(n)
for name in ("S","S0","null_iie","null_ide"):
    m = law.LAWS[name]
    print(name, "MC", [f"{t:.5f}±{s:.5f}" for t,s in (mc_theta(m,a,b) for a,b in law.BLOCKS)], "declared", np.round(law.truth(m),5))
def eif_sd(name):
    m = law.LAWS[name]; g = law.grid(m); w = g["weight"].to_numpy(); w = w/w.sum()
    A,Y,M1,M2,W1,W2,W3 = (g[c].to_numpy() for c in ("A","Y","M1","M2","W1","W2","W3"))
    Z = g["Z"].to_numpy() if m.has_z else np.zeros(len(g))
    X = np.column_stack([A,W1,W2,W3])
    Ds = []
    for ap, ast in law.BLOCKS:
        ga = lambda a: m.g1(W1,W2,W3) if a==1 else 1-m.g1(W1,W2,W3)
        ha = lambda a: m.h1(M1,M2,W1,W2,W3) if a==1 else 1-m.h1(M1,M2,W1,W2,W3)
        if m.has_z:
            q1 = m.q1(ap,W1,W3); qZ = np.where(Z==1,q1,1-q1)
            r1 = m.r1(ap,M1,M2,W1,W2,W3); rZ = np.where(Z==1,r1,1-r1)
            yt = q1*m.b(ap,1.,M1,M2,W1,W2,W3)+(1-q1)*m.b(ap,0.,M1,M2,W1,W2,W3)
            db = m.b(ap,1.,M1,M2,W1,W2,W3)-m.b(ap,0.,M1,M2,W1,W2,W3)
        else:
            qZ = rZ = 1.0; q1 = 0.0; yt = m.b(ap,0.,M1,M2,W1,W2,W3); db = np.zeros(len(g))
        # conditional means given (A = ast, W): exact group means on the grid, evaluated at every row's W
        Xs = X.copy(); Xs[:,0] = ast
        rows = A==ast
        v = law.GroupMean().fit(X[rows], yt[rows], w[rows]).predict(Xs)
        du = law.GroupMean().fit(X[rows], db[rows], w[rows]).predict(Xs)
        bobs = m.b(ap,Z,M1,M2,W1,W2,W3)
        HY = (A==ap)/ga(ast) * qZ*ha(ast)/(rZ*ha(ap))
        D = HY*(Y-bobs) + (A==ap)/ga(ap)*du*(Z-q1) + (A==ast)/ga(ast)*(yt-v) + v
        theta = np.sum(w*D); Ds.append(D-theta)
        print(f"  {name} block {ap,ast}: P D = {theta:.6f}")
    for nm,(i,j) in law.EFFECTS.items():
        print(f"  {name} {nm}: eff SD at n=2000 = {np.sqrt(np.sum(w*(Ds[i]-Ds[j])**2)/2000):.5f}")
for name in ("S","S0"):
    eif_sd(name)
print("declared bounds/sqrt(n):", {k: round(v/np.sqrt(2000),5) for k,v in study.EFFICIENCY_BOUNDS.items() if k.split('_')[0] in ('S','S0') and not k.startswith('S_cont') and 'theta' not in k})
