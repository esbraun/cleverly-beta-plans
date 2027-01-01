"""Does the guard take away converged verdicts on user-like data? default step_size and max_iter unless stated."""
from guard import *
import sys
from rev2dat import dat
from sklearn.linear_model import LogisticRegression
from time import process_time
kinds=sys.argv[2].split(',')
for kind in kinds:
    lost=steps=same=0; mv=0; cb=cf=0; t=[0,0]; mx=0
    N=int(sys.argv[1])
    for i in range(N):
        d=dat(kind,i); kw={}
        if kind=='overlap': kw=dict(treatment_learner=LogisticRegression())
        o=[]
        for s,w in enumerate((h.walk_curve,fixed)):
            t0=process_time()
            with patch.object(h,'walk_curve',w):
                r,e,f,_=run(d,0,max_iter=400,outcome_learner=LogisticRegression(),**kw)
            t[s]+=process_time()-t0; o.append((e,f))
        (a,fa),(b,fb)=o; cb+=fa.converged; cf+=fb.converged
        lost+=(fa.converged and not fb.converged); mx=max(mx,fb.n_iter-fa.n_iter)
        if a.plugin_std_error>0: mv=max(mv,abs(a.psi-b.psi)/a.plugin_std_error)
    print('%-10s n=%d base conv %d guard conv %d lost %d max extra steps %d max move %.2g SE cpu %.1f %.1f'%(kind,N,cb,cf,lost,mx,mv,*t),flush=True)
