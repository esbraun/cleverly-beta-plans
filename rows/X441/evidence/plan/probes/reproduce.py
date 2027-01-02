import inspect, time
from tests.studies import mar_hidden as m
import numpy as np

# Reuse only the law and public fitting code, never the registered RNG.
src = inspect.getsource(m.one)
src = src[:src.index('    ref, _')].replace('def one(j, i, smoke):','def draw(j,i,variant=(.012,.02,.9)):')
src = src.replace('42682137 if smoke else 42682139','1741938627').replace('0.012, 0.5','variant[0], 0.5').replace('0.02 if law','variant[1] if law').replace('0.05, 0.9]]','0.05, variant[2]]]')
src = src.replace('"rr", "or"),','"rr", "or", "par", "paf"),').replace('return es,','return es+[f["par"],f["paf"]],')
src=src.replace("w = rng.binomial(1, p, n)", "if law==6 and variant[2]==.1: Q[:]=[[.95,.95],[.95,.1]]\n        w = rng.binomial(1, p, n)")
exec(src+'''    es, notes = fit("all")
    return es, np.array(truth+[o-b,1-b/o]), r[focal].sum(), notes, w.sum(), d
''',vars(m))
draw=m.draw
if __name__=='__main__':
    t=time.process_time()
    rows=[]
    for i in range(200):
        es,y,n,notes,_,_=draw(14,i)
        e=es[4]
        l,h=e.ci
        rows.append([n==0,l<=y[4]<=h,h<y[4]])
        if i==0 or (not n and h<y[4] and sum(x[2] for x in rows)<4):
            print(i,n,e.psi,e.ci,y[4],str(e.inference),str(e.support)[:180],notes,flush=True)
    a=np.array(rows)
    print(a.sum(0),a[a[:,0]].sum(0),time.process_time()-t)
