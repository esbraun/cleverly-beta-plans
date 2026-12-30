"""Compare configured variance with the same fits solved to default precision."""
from rates import run,settled,scores,Path,time
from full import reason
import numpy as np

def one(x):
    return next(iter(x.estimates.values()))

def se(route,x,c):
    z=np.array([one(a).inference_value for a in c])
    center=z.mean() if route=='J' else one(x).inference_value
    return np.sqrt((len(z)-1)/len(z)*sum((z-center)**2))

def check(route,seed,j,b,k,base,**kw):
    x,c,w=run(route,seed,j,step_bound=b,max_iter=k,**kw)
    e=one(x)
    if not settled(x) or not e.supplies_inference or len(c)!=j: return
    bad=[a for a in c if not settled(a)]
    if not bad: return
    y,d,_=base
    assert all(map(settled,[y]+d)) and len(d)==j and one(y).supplies_inference
    assert abs(se(route,x,c)-e.std_error)<1e-9
    target=se(route,x,d) # change only child values, hold full centre
    assert abs(se(route,y,d)-one(y).std_error)<1e-9
    truth=.5 if route=='L' else 0.
    return [len(bad),sum(bool(reason(a)) for a in bad),max(f.relative_score_norm for a in bad for f in scores(a)),
            e.std_error,target,e.std_error/target-1,e.ci[0]<=truth<=e.ci[1],
            max(abs(one(a).psi-one(v).psi) for a,v in zip(c,d)),e.psi,*e.ci]

if __name__=='__main__':
    path=Path(__file__).with_suffix('.csv')
    if not path.exists(): path.write_bytes(b'route,seed,J,bound,steps,bad,unsolved,maxrel,se,root,err,contains,max_delta,psi,lo,hi,cpu\n')
    done={tuple(row.split(',')[:5]) for row in path.read_text().splitlines()}
    for seed in [370,371,372,373]:
        for route in 'JRL':
            j=10 if route=='J' else 16
            cases={'J':[(.1,5),(.1,7),(.01,10),(.005,12)],
                   'R':[(.1,5),(.1,4),(.003,8),(.001,10)],
                   'L':[(.002,1),(.003,1),(.005,1),(.01,1)]}
            base=None
            for b,k in cases[route]:
                if tuple(map(str,[route,seed,j,b,k])) in done: continue
                t=time.process_time()
                if base is None: base=run(route,seed,j)
                row=check(route,seed,j,b,k,base) or ['']*11
                with path.open('a',newline='') as out:
                    print(route,seed,j,b,k,*row,round(time.process_time()-t,4),sep=',',file=out)
