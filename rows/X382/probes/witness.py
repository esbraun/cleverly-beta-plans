"""Equality, unit scaling, saved diagnostics and fixed jackknife assignment."""
from check import *
from cleverly.utils.bounds import OutcomeFloor
from cleverly.inference.cluster_jackknife import jackknife_fold_refusal
from cleverly.validation import longitudinal as val

w=np.array([1.,1.,0.])
for active in (False,True):
    switch(t.pd.DataFrame({"wt":w}),active)
    for y,q in [([0.,0.,1.],[0.,0.,.4]),([0.,0.,0.],[0.,0.,.4]),
                ([0.,0.,1.],[0.,.2,.4]),([1.,1.,0.],[1.,1.,.6])]:
        r=seq._fluctuate_node(np.array(y),np.array(q),w,w>=0,label="a",time=1,
                              floor=OutcomeFloor(.001,.999),max_iter=100,tol=1e-9)
        print(active,y,q,r.n_iter,r.rooted,r.targeted.observed,flush=True)
        if active:
            assert (r.n_iter==0 and r.rooted)==(q[1]==y[1])

for cls in (LTMLE,SDR):
    results=[]
    for unit in [1.,1000.,.001]:
        d=t.sample(7)
        d.wt*=unit
        saved=pickle.loads(bits(fit(d,cls)))
        t.current=seq.current=saved.data.weights
        val.constant_target=t.masked
        diag=val._longitudinal_nuisances(saved)
        e=next(iter(saved.estimates.values()))
        print(cls.__name__,unit,e.psi,e.inference,e.plugin_std_error,
              e.node.loadings.nodes if e.node else None,
              [(o.regimen,o.time) for o in diag.omissions],flush=True)
        results.append((e.psi,e.plugin_std_error))
    np.testing.assert_allclose(results,np.repeat(results[:1],3,axis=0),rtol=1e-10,atol=1e-12)

for mass in (0.,1.):
    w=np.ones(12)
    w[0]=mass
    refusal=jackknife_fold_refusal(np.arange(12),w,np.arange(12)//2,6)
    print("jackknife",mass,refusal)
    assert (refusal is None)==bool(mass)
