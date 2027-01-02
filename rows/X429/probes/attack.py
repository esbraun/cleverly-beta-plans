from norm import ip,raw,norm,np
from check import run,draw,_iptw,warnings
from cleverly.estimators.serialize import dumps,loads
from tests.unit.test_adaptive_iptw_repeats import _draw_estimates
warnings.simplefilter("ignore")
for c in (1.,1e-4,1e6):
    gaps=[]
    for i in range(20):
        ip.solve_bounded_mechanism=raw
        _,x,_=run(i,c)
        ip.solve_bounded_mechanism=norm
        _,y,_=run(i,c)
        gaps.append(abs(np.array([x.psi,x.std_error,*x.ci])-[y.psi,y.std_error,*y.ci])/x.std_error)
    print("shift",c,np.max(gaps,0))
for kind in ("reverse","zero","fold","cluster","constant","all","rare","bound","cap","strata"):
    out=[]
    for c in (1.,1e-4,1e6):
        d,p=draw(0,600,.5)
        j=np.arange(600)
        opts=dict(estimands=("ate",),random_state=1)
        kw=dict(covariates=["W1","W2"])
        if kind=="reverse" and c!=1: j=j[::-1]
        if kind=="zero":
            if c==1: j=j[30:]
            else:
                d["wt"]=(j>=30).astype(float)
                kw.update(weights="wt",mechanism_law="target")
        if kind=="fold": opts.update(cross_fit=True,n_folds=3,repeats=3)
        if kind=="cluster": d["cl"]=j//3; kw.update(id="cl")
        if kind=="strata": d["S"]=j%2; kw.update(strata=["S"],covariates=["W1","W2","S"])
        if kind=="constant": d.loc[d.A==1,"Y"]=0
        if kind=="all": d.Y=2.
        if kind=="rare": d.A=(j<12).astype(int); p[:]=.025; opts.update(g_bounds=(.001,.999))
        if kind=="bound": p=np.clip(p,.35,.65); opts.update(g_bounds=(.35,.65))
        if kind=="cap": opts.update(max_iter=1)
        try:
            f=_iptw(**opts).fit(d.assign(Y=d.Y*c).iloc[j].reset_index(drop=True),
                treatment="A",outcome="Y",treatment_probabilities=np.c_[1-p,p][j],**kw).single()
            e=f.estimates["ate"]
            r=f.extra["adaptive_iptw"]
            assert loads(dumps(f)).estimates["ate"].psi==e.psi
            if kind=="reverse": assert f.estimator.refit(f.data).estimates["ate"].psi==e.psi
            if kind=="fold":
                for z,v in zip(f.repeats,_draw_estimates(f),strict=True):
                    assert v["ate"].psi==z.psi["ate"]
            out.append((e.psi/c,r.stop,r.rounds,e.inference,sum(r.bound_active.values())))
        except Exception as ex: out.append((type(ex).__name__,str(ex)[:75]))
    print(kind,out)
for k in ("zero","few","pinned","tiny"):
    n=600
    a=(np.arange(n)%3==0).astype(float)
    w=np.ones(n)
    g=np.full(n,.45)
    h=np.ones((n,1))
    if k=="zero": h[:]=0; w[0]=0; h[0]=10
    if k=="few": h[3:]=1e-16
    if k=="pinned": a[:]=1
    if k=="tiny": h*=1e-100
    for m in (raw,norm):
        z=m(a,g,h,w,bounds=(.1,.9))
        print(k,m.__name__,z.relative_score,z.epsilon,z.propensity[0],z.failure)
