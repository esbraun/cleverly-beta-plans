
import sys
import numpy as np
seed, N, R, INTER = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
K = 5
bt = np.array([INTER, .3, -.2, .1, 0.])
_z = np.random.default_rng(99).standard_normal(4_000_000) * np.sqrt(0.14) + INTER
_g = 1/(1+np.exp(-_z)); NU = float(np.mean(1/_g + 1/(1-_g)))
ex = lambda z: 1/(1+np.exp(-z))
def fit(x, a):
    th = np.zeros(x.shape[1])
    for _ in range(50):
        g = ex(x@th); J = (x*(g*(1-g))[:, None]).T@x; s = np.linalg.solve(J, x.T@(a-g)); th += s
        if np.max(np.abs(s)) < 1e-12: break
    return th
def phi(a, g, power):
    p = power
    f = a/g**p + (1-a)/(1-g)**p
    f1 = -p*a/g**(p+1) + p*(1-a)/(1-g)**(p+1)
    f2 = p*(p+1)*a/g**(p+2) + p*(p+1)*(1-a)/(1-g)**(p+2)
    return f, f1, f2
def Bterm(x, a, th, train, test, n, power):
    g = ex(x@th); q = g*(1-g); f, f1, f2 = phi(a, g, power)
    xt = x[test]
    D = ((f1*q)[test][:, None]*xt).sum(0)/n
    G = (xt*(f2*q**2 + f1*q*(1-2*g))[test][:, None]).T@xt/n
    xr = x[train]; J = (xr*q[train][:, None]).T@xr; Ji = np.linalg.inv(J)
    s = xr*(a[train]-g[train])[:, None]; V = Ji@(s.T@s)@Ji
    lev = np.einsum('ij,jk,ik->i', xr, Ji, xr); levV = np.einsum('ij,jk,ik->i', xr, V, xr)
    first = -((q[train]*(a[train]-g[train])*lev)[:, None]*xr).sum(0)
    hv = -((q*(1-2*g))[train]*levV)@xr
    beta = Ji@(first + 0.5*hv)
    return D@beta + 0.5*np.trace(G@V), D, Ji, g
rng = np.random.default_rng(seed)
est, bc, se, se_c = [], [], [], []
for _ in range(R):
    n = N; w = rng.standard_normal((n, 4)); x = np.column_stack([np.ones(n), w]); a = (rng.random(n) < ex(x@bt)).astype(float)
    folds = np.array_split(rng.permutation(n), K)
    al2 = np.zeros(n); mech = np.zeros(n); B2 = B4 = 0.0
    for k in range(K):
        test = folds[k]; train = np.concatenate([folds[j] for j in range(K) if j != k])
        th = fit(x[train], a[train])
        b2, D, Ji, g = Bterm(x, a, th, train, test, n, 2)
        b4, *_ = Bterm(x, a, th, train, test, n, 4)
        B2 += b2; B4 += b4
        al2[test] = phi(a, g, 2)[0][test]
        mech[train] += n*(x[train]*(a-g)[train][:, None])@(Ji@D)
    nu = al2.mean(); psi = al2 - nu + mech
    v = (psi**2).mean()
    vc = v - B4 + 2*nu*B2
    est.append(nu); bc.append(nu - B2); se.append(np.sqrt(v/n)); se_c.append(np.sqrt(max(vc, 1e-12)/n))
est, bc, se, se_c = map(np.array, (est, bc, se, se_c))
print(f"n={N} inter={INTER}: raw bias {est.mean()-NU:.4f} sd {est.std():.4f}; bc bias {bc.mean()-NU:.4f} sd {bc.std():.4f}; SE {se.mean():.4f} ratio {se.mean()/bc.std():.3f} cov {np.mean(abs(bc-NU)<=1.96*se):.3f}; SEc {se_c.mean():.4f} ratio {se_c.mean()/bc.std():.3f} cov {np.mean(abs(bc-NU)<=1.96*se_c):.3f}")
