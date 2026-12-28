import sys, warnings, pickle, time
sys.path[:0] = ["/tmp/x343", "/home/user/cleverly-tmle"]; warnings.simplefilter("ignore")
import numpy as np, parts as PP
from joblib import Parallel, delayed
from scipy import stats
def many(cell, targets, r):
    return [one(cell,t,r,k) for k,t in enumerate(targets)]
MEMO={}
def one(cell, target, r, k=0):
    warnings.simplefilter("ignore")
    from tests.studies import projection_thin_cells as S; laws = S.laws
    from cleverly.inference._silent_outcomes import _block_sums
    c = S.CELLS[cell]; T = laws.truths(c.law)
    f = laws.draw(c.law, S.sample_rng(cell, r, 0))
    try:
        if k==0: MEMO['r']=None; MEMO['r']=laws.fit(c.law, f)
        res=MEMO['r']
    except Exception as x: return None
    if res is None: return None
    e = dict(zip(T, res.estimates.values(), strict=True))[target]; p, = e.deciding; a = p.coefficients; d = p.design
    if d.unestimable_shares(a)[0] > .1: return None
    se = float(np.sqrt(a @ d.variance @ a)); df = float(d.deciding_dfs(a)[0]); q = stats.t.ppf(.975, df) if df < 39 else 1.96
    whole=[np.abs(b.loadings)@np.abs(a) for b in d.outcomes]; fl=1e-9*max(w.max() for w in whole)
    B = [(b.cause, _block_sums(b, a, fl)) for b in d.outcomes]
    raw=[(b.cause,(b.loadings@a).astype('f4'),b.scale.astype('f4'),b.values[b.codes].astype('f4'),b.variance) for b in d.outcomes]
    raw=[(c_,x[np.abs(x)>.2*np.abs(x).max()],s[np.abs(x)>.2*np.abs(x).max()],y[np.abs(x)>.2*np.abs(x).max()],v) for c_,x,s,y,v in raw]
    return dict(r=r, psi=e.psi, t=T[target], se=se, df=df, z=(e.psi-T[target])/se, cov=abs(e.psi-T[target]) <= q*se, s=p.silent_share, P=PP.parts(d,a), n=d.rows.count)
if __name__ == "__main__":
    import diag4 as X
    cell, target, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); t0=time.time()
    A = Parallel(4)(delayed(X.many)(cell, target.split(','), r) for r in range(N))
    for k, target in enumerate(target.split(',')):
        R=[a[k] for a in A if a[k]]
        pickle.dump(R, open(f"/tmp/x343/d4_{cell}_{target}.pkl", "wb"))
        s = np.array([q["s"] for q in R]); c = np.array([q["cov"] for q in R]); z = np.array([q["z"] for q in R])
        psi=np.array([q["psi"] for q in R]); se=np.array([q["se"] for q in R])
        for nm, m in (("all", s > -1), ("withheld", s > .1), ("label", (s > .01) & (s <= .1)), ("clear", s <= .01), ("kept", s<=.1)):
            print(nm, m.sum(), "cover %.3f" % c[m].mean(), "mean z %.2f" % z[m].mean(), "sd psi/mean se %.3f" % (psi.std() / se[m].mean()), "sd z %.2f"%z[m].std())
        print(time.time()-t0)
