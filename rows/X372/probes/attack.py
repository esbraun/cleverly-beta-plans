from guard import *
from cleverly.estimators.serialize import dumps, loads
from time import process_time
start = process_time()
with patch.object(h,'walk_curve',fixed):
    moved = 0
    for i in range(12):
        pair = [run(ordinary(i),s,step_size=.02) for s in (0,1)]
        moved += sum(x[2].n_iter!=n for x,n in zip(pair,[(30,28),(28,27),(28,28),(24,23),(31,31),(25,25),(23,23),(28,28),(25,25),(38,38),(26,26),(22,22)][i]))
        assert all(x[2].converged and np.isfinite(x[1].ci).all() for x in pair)
        print(i,*(x[2].n_iter for x in pair),'%.2g'%(abs(pair[0][1].psi-pair[1][1].psi)/pair[0][1].plugin_std_error))
    print('moved',moved,'CPU',round(process_time()-start,2))
    d = ordinary(0)
    for name,data,kw in [
        ('reverse',d.iloc[::-1],{}),('zero',d.assign(wt=(d.index>9)*1.),{}),
        ('clusters',d.assign(c=d.index%40),dict(iterate='best')),
        ('units',d.assign(W=d.W*.01),{}),('flat',d.assign(Y1=0,Y2=0),{}),
        ('limit',d,dict(g_bounds=(.6,1.))),('split',d,dict(repeats=2,random_state=372889014))]:
        cls = L.LTMLE
        def make(*a,**k):
            if name=='split':
                k['n_folds']=3
            global est
            est=cls(*a,**k)
            return est
        try:
            with patch.object(L,'LTMLE',make):
                r,e,f,w = run(data,0,step_size=.02,**kw)
            print(name,e.psi,f.n_iter,f.converged,w)
            if name=='split':
                print('draws',[x.msm_fits[0].hazard.n_iter for x in r.repeats])
            if name=='reverse':
                print('contrast',r.contrast(lambda x:x[0]-x[1],list(r.estimates)[-2:]).psi)
                print('refit',est.refit(r.data).msm_fits[0].hazard.n_iter)
                print('saved',loads(dumps(r)).msm_fits[0].hazard.n_iter)
        except Exception as exc:
            print(name,type(exc).__name__,str(exc)[:100])
    for s in (1,0):
        r,e,f,w = run(cell(),s,step_size=.02,alpha=.9999995,
                      outcome_learner=DecisionTreeClassifier(random_state=0))
        print('rare',s,e.psi,e.plugin_std_error,e.inference,e.support.label,f.n_iter,f.converged,f.trace[-1],w)
