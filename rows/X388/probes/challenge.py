"""Run via amend.py simple. Compare solves on identical rows with a weighted QR control."""
from links import solve, expit
from trial import *
from limits import tiled, mt
from sklearn.linear_model import LinearRegression
warnings.simplefilter("ignore")
simple_mode = hasattr(msm, "_refined")


def paired(z, w, m, s, link, group):
    n = len(z)
    x = np.column_stack((np.ones(n), m+s*z))
    h = np.where(np.arange(n) % 3, 1., .7)
    a = w*h
    g = x.T @ (x*a[:, None])/w.sum()
    d = np.sqrt(g.diagonal())
    rc = msm._rcond(g/np.outer(d,d))
    if rc < 1e-10:
        print(link, n, m, s, "outside", rc)
        return
    eta = .2+.3*z
    q = dict(identity=eta, log=np.exp(eta), logit=expit(eta))[link]
    def fitx(mat):
        return msm.solve_projection(mat[:,None,:],h[:,None],q[:,None],w,link)
    simple = fitx(x)
    r = np.linalg.qr(x/d*np.sqrt(a[:,None]/w.sum()),mode="r")*d
    qr = back(fitx(normalized(x,r)),r)
    T = np.array([[1.,m],[0.,s]])
    def errors(f):
        coeff = max(abs(T@f.beta-[.2,.3]))
        slope = dict(identity=np.ones(n),log=q,logit=q*(1-q))[link]
        noise = .1*np.cos(np.arange(n))
        def curve(J,X):
            ic = np.linalg.solve(J,(X*(a*noise)[:,None]).T).T
            return np.stack([np.bincount(group,weights=v) for v in ic.T],1)
        X = np.column_stack((np.ones(n),z))
        ref = curve(X.T@(X*(slope*a)[:,None])/w.sum(),X)
        se = max(abs((curve(f.jacobian,x)@T.T).std(0)/ref.std(0)-1))
        return f"{f.converged} {coeff:.3g} {se:.3g}"
    print(link,n,m,s,f"{rc:.4g}",errors(simple),errors(qr),flush=True)


if simple_mode:
    rng = np.random.default_rng(3988)
    for n in (9, 960):
        z = rng.normal(size=n)
        w = rng.lognormal(0,.8,n)
        w[::7] = 0.
        for link in ("identity","log","logit"):
            for m,s in [(310,.5),(2015,3),(0,-1e-12),(0,1e12),(44000.13,1),(49999.,1)]:
                paired(z,w,m,s,link,np.arange(n)%17)
    for link in ("ratio","log","logit"):
        print(link, "known max", max(max(abs(np.array([[1,m],[0,s]])@solve(link,m,s).beta-[.2,.3]))
                                     for m,s in [cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]))
    for m in (45000.13,):
        z = np.tile([-1.,1.],30000)
        x = np.column_stack([np.ones(len(z)),m+z])
        def tiles():
            for j in range(0,len(z),997):
                sl = slice(j,j+997)
                w = np.ones_like(z[sl])
                yield x[sl,None,:],w[:,None],(.5+.2*z[sl])[:,None],w
        f = msm.solve_projection_tiles(tiles,len(z),2,"identity")
        print("61 tiles",max(abs(np.array([[1,m],[0,1]])@f.beta-[.5,.2])))
    mt.node_arms.TILE_BYTES = 2**17
    ref = tiled(0,1)
    for m,s in [cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
        v=tiled(m,s)
        print("tiled",m,s,max(abs(v[:3]-ref[:3])),max(abs(v-ref)))

else:
    enable()

def small(m,s):
    r=np.random.default_rng(184)
    n=612
    z,w=r.normal(size=(2,n))
    a=r.binomial(1,.5,n)
    y=.2*w+.3*z+a*(.5+.4*z)+r.normal(size=n)
    data=pd.DataFrame(dict(Y=y,A=a,V=m+s*z,W=w,S=(np.arange(n)<12).astype(int),
                           wt=np.where(np.arange(n)%8==0,0.,r.uniform(.2,2,n)),g=np.arange(n)%17))
    x=TMLE(random_state=7,cross_fit=False,simultaneous=False,
           outcome_learner=make_pipeline(StandardScaler(),LinearRegression()),
           treatment_learner=make_pipeline(StandardScaler(),LogisticRegression()),
           msm=MSM.linear(modifiers=("V",))).fit(data,outcome="Y",treatment="A",
           covariates=["V","W","S"],weights="wt",id="g",strata=["S"]).single()
    return {k:(v.psi*s,v.plugin_std_error*s,v.support.label,v.inference) for k,v in x.estimates.items() if "V" in k}
for m,s in [(0,1),(310,.5),(2015,3),(0,1e-12),(0,1e12)]:
    print("small",m,s,small(m,s),flush=True)

if not simple_mode:
    import blipcheck
    def adapt(node,data,rows,fit,phi,weight,kappa,prefix=None,**kw):
        if prefix is not None:
            original=prefix
            def prefix(targeted,unused):
                d=np.sqrt(np.average(phi**2,weights=data.weights[rows]*weight,axis=0))
                z=phi/d if transform(phi,data.weights[rows]*weight) is not None else phi
                slots=bl._slot_values(node,fit)
                return original(targeted,np.stack([bl._targets(node,z,weight,
                    [v.fold_first[j] for v in slots]) for j in range(3)]))
        return blipcheck.mapped(node,data,rows,fit,phi,weight,kappa,prefix,**kw)
    bl._read_node=adapt
from routes import b, phi0
law = b.laws.law_q()
law = replace(law, features={3:law.features[3]})
for m,s in [(0,1),(0,-1e-12),(0,-1e12),(315,-.75)]:
    def coding(*a):
        x = phi0(*a)
        x[:,1] = m+s*x[:,1]
        return x
    bl._phi=coding
    result=b.fit(law,copies=3)
    T=np.array([[1,m],[0,s]])
    ic=b.curves(result,3)@T.T
    if (m,s)==(0,1):
        ref=ic
    print("three folds",m,s,max(abs(T@b.reported(result,3)-b.truth(law,3))),np.max(abs(ic-ref)))
