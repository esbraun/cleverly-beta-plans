import sys,warnings
warnings.simplefilter('ignore')
sys.path.append('plans/rows/X359/evidence')
import measure as m,numpy as np
f,_=m.draw('two','binary',1000,np.random.default_rng(359))
for guard in [('g',),('Q',)]:
    args=dict(guard=guard,**m.reduced('linear'))
    r=m.fit(f,'binary','two',**args)
    for lo in [.01,.3]:
        b=(lo,1-lo)
        print(guard,b,((f.p1<lo)|(f.p1>1-lo)).sum())
        for direct in [True,False]:
            try:
                d=r.estimator.retarget(r.data,r.nuisance,estimands=('cate_projection',),g_bounds=b)[0] if direct else m.fit(f,'binary','two',g_bounds=b,**args).estimates
                print(direct,[round(v.psi,5) for v in d.values()])
            except Exception as ex:print(direct,type(ex).__name__)
