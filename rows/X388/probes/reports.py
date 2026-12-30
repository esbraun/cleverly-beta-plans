from trial import *
from tests.unit import test_projection_fold_rank as t
from tests.unit import test_replicate_projection_fits as rp
from sklearn.linear_model import LinearRegression
from cleverly.estimators.serialize import dumps,loads
from edges import routes
def screen():
    # Complete rank panels, conditional on the parent passing.
    for n in [300,1200]:
        ix=[np.random.default_rng(seq).integers(n,size=n) for seq in np.random.SeedSequence(0).spawn(60)]
        folds=[test for _,test in t.random_partition(n,5,seed=0)]
        psu=np.arange(n)//(n//20)
        for m,s in [(0,1),(305,1),(310,1),(315,1),cases['K'],cases['birth'],cases['year']]:
            count=np.zeros((3,3),int)
            for seed in range(388,408):
                v=m+s*np.random.default_rng(seed).normal(size=n)
                x=np.column_stack([np.ones(n),v])
                a=np.vstack([np.column_stack([np.ones(n),np.full(n,i),v]) for i in [0,1]])
                def rescued(y):
                    return int(gate(y.T@y,range(y.shape[1])))
                for k,parts in enumerate([ix,[psu!=j for j in range(20)],folds]):
                    if rescued(a): continue
                    r=sum(rescued(np.vstack([a[:n][idx],a[n:][idx]]) if k!=1 else a) for idx in parts)
                    count[k]+=[1,r>0,r]
            print(n,m,s,count.tolist(),flush=True)
def public():
    d=t.frame([0])
    z=np.random.default_rng(388).normal(size=t.N)
    for m in [305,310,315]:
        x=t.fit(d.assign(V=m+z),cross_fit=False,n_bootstrap=60,**t.msm(additive=True)).single()
        e=list(x.estimates.values())[-1]
        print(m,e.psi,e.ci,e.bootstrap.ci,np.nanstd(x.bootstrap.draws[list(x.estimates)[-1]],ddof=1),flush=True)
    for seed in range(388,408):
        v=315+np.random.default_rng(seed).normal(size=400)
        y=np.column_stack([np.ones(400),v])
        if not gate(y.T@y,range(2)) and any(gate(q.T@q,range(2)) for q in [y[np.arange(400)//10!=j] for j in range(40)]):
            frame,rep=rp.design(rp.units().assign(V=v),'JK1')
            x=rp.point(frame,rep,**t.msm(additive=True),estimands=['msm'],replicate_variance='refit')
            e=rp.named(x,'V')
            print('JK1',seed,e.psi,e.ci,e.replicate.failed_replicates,flush=True)
            break
def strata():
    for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
        d=t.frame([0]).assign(S=np.arange(t.N)%2,V=m+s*np.random.default_rng(388).normal(size=t.N))
        for k in [t.contrast(),t.msm(additive=True)]:
            x=t.fit(d,columns={'strata':'S'},cross_fit=False,outcome_learner=make_pipeline(StandardScaler(),LinearRegression()),**k).single()
            e=list(loads(dumps(x)).estimates.values())[-1]
            print('stratum',m,s,e.psi*s,np.asarray(e.ci)*s,flush=True)
if __name__=='__main__':
    start=process_time()
    screen()
    print('base')
    public()
    print('trial')
    enable()
    public()
    strata()
    routes()
    print('CPU',process_time()-start)
