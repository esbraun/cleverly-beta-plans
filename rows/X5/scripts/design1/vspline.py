import numpy as np
from tests.studies import _mediation_static_law as law
for name in ("S","S0"):
    m = law.LAWS[name]; g = law.grid(m); w = g["weight"].to_numpy()
    zs = (0.0,1.0) if m.has_z else (0.0,)
    for ap, ast in law.BLOCKS:
        # pseudo-outcome Ytilde and Delta-b for block (ap, ast) on rows with A = ast
        yt = sum((m.q1(ap,g.W1,g.W3) if z==1 else 1-m.q1(ap,g.W1,g.W3))*m.b(ap,z,g.M1,g.M2,g.W1,g.W2,g.W3) for z in zs) if m.has_z else m.b(ap,0.0,g.M1,g.M2,g.W1,g.W2,g.W3)
        yt = np.asarray(yt, float)
        X = g[["A","W1","W2","W3"]].to_numpy()
        rows = X[:,0]==ast
        exact = law.GroupMean().fit(X[rows], yt[rows], w[rows]).predict(X[rows])
        spl = law.ArmSplineRegression().fit(X[rows], yt[rows], w[rows]).predict(X[rows])
        ww = w[rows]/w[rows].sum()
        rms = np.sqrt(np.sum(ww*(spl-exact)**2)); sd = np.sqrt(np.sum(ww*(exact-np.sum(ww*exact))**2))
        out = f"{name} v({ap},{ast}): rms(spline-exact)={rms:.2e}  sd(v)={sd:.3f}"
        if m.has_z:
            du = np.asarray(m.b(ap,1.0,g.M1,g.M2,g.W1,g.W2,g.W3)-m.b(ap,0.0,g.M1,g.M2,g.W1,g.W2,g.W3),float)
            e2 = law.GroupMean().fit(X[rows], du[rows], w[rows]).predict(X[rows])
            s2 = law.ArmSplineRegression().fit(X[rows], du[rows], w[rows]).predict(X[rows])
            out += f" | u: rms={np.sqrt(np.sum(ww*(s2-e2)**2)):.2e} sd(u)={np.sqrt(np.sum(ww*(e2-np.sum(ww*e2))**2)):.3f}"
        print(out)
