"""Run from probes with the library and src on PYTHONPATH. Argument 0 or 1 splits seeds. Use reference for unmodified seed zero."""
from pathlib import Path
import csv, sys, time
sys.path.append(str(Path(__file__).resolve().parents[1]/'independent-review'))
import crossfit as c
reference=sys.argv[1]=='reference'
if not reference:
    import quick
    quick.install()
from sklearn.linear_model import LogisticRegression
cache={}
fit=LogisticRegression.fit
def cached(self,X,y,sample_weight=None):
    key=(np.asarray(X).shape,np.asarray(X).tobytes(),np.asarray(y).tobytes(),
         None if sample_weight is None else sample_weight.tobytes())
    assert self.C==np.inf and self.max_iter==2000
    if key not in cache:
        fit(self,X,y,sample_weight)
        cache[key]=vars(self).copy()
    else:
        vars(self).update(cache[key])
    return self
if not reference: LogisticRegression.fit=cached
part=0 if reference else int(sys.argv[1])
path=Path('reference.csv' if reference else f'fold{part}.csv')
done=set()
if path.exists():
    with path.open() as f:
        for r in list(csv.reader(f))[1:]:
            assert len(r)==14
            done.add(tuple(r[:5]))
with path.open('a',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    if not f.tell(): w.writerow('folds n seed known slot error se width h0 h1 hit supported elapsed cpu'.split())
    for i in range(part,1 if reference else 200,2):
        for n in (500,1000):
            for folds in (5,10):
                cache.clear()
                for known in (0,1):
                    for slot in ('r100','q100','t40'):
                        key=(folds,n,i,known,slot)
                        if tuple(map(str,key)) in done: continue
                        def estimator(**kw):
                            return original(**(kw|dict(n_folds=folds)))
                        from cleverly.estimators import DRTMLE as original
                        c.DRTMLE=estimator
                        t=time.process_time()
                        r=c.one((slot,known,True,n,10000+i))
                        w.writerow([*key,*r[5:],time.process_time()-t])
                        f.flush()
                        if not r[6]: print(key,r,flush=True)
