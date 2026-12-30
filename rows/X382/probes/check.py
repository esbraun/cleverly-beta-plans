"""Decision check. One fit at a time, opt in only for the tested paths."""
import pickle
import importlib
import warnings
from time import process_time
import trial as t
from trial import LTMLE, SDR, seq, np
warnings.simplefilter("ignore")

# Preserve original functions, including the MSM import.
names = ["_fluctuate_node", "_fluctuate_node_ruled", "_fluctuate_node_bounded"]
t.sdr = importlib.import_module("cleverly.longitudinal.sdr")
old = [getattr(seq, k) for k in names]
t.patch()
new = [getattr(seq, k) for k in names]
t.model_impl.constant_target = t.original

def switch(d, active):
    t.current = seq.current = d.wt.to_numpy()
    seq.constant_target = t.sdr.constant_target = t.masked if active else t.original
    for k, fn in zip(names, new if active else old):
        setattr(seq, k, fn)

from cleverly.longitudinal import estimator
draw = estimator._SequentialEstimator._fit_draw

def guarded(self, prepared, *args, **kw):
    # Single-process experiment. Resolve the actual draw before any recursion.
    enabled = (type(self) in (SDR,LTMLE) and self.msm is None and kw["model"] is None
               and self.survival_model=="iterated_mean")
    switch(t.pd.DataFrame({"wt":prepared.weights}),enabled)
    return draw(self,prepared,*args,**kw)

def fit(d, cls, active=True, msm=False, **kw):
    switch(d, False)
    estimator._SequentialEstimator._fit_draw = guarded if active else draw
    return t.fit(d, cls, msm, **kw)

def status(r):
    return [(k,e.inference,e.node is not None,e.support.label) for k,e in r.estimates.items()]

def bits(r):
    return pickle.dumps(r,protocol=5)

seeds = [7,11,18,26,47,67,73,80,95,102,115,138,144,188]
if __name__ == "__main__":
    from cleverly import provenance
    from datetime import datetime
    class Fixed(datetime):
        @classmethod
        def now(cls,tz=None):
            return cls(2026,12,30,tzinfo=tz)
    provenance.datetime=Fixed
    start = process_time()
    from collections import Counter
    projected = Counter()
    delta = 0
    for i in seeds:
        d = t.sample(i)
        deleted = d[d.wt>0].reset_index(drop=True)

        positive = d.assign(wt=1+d.W)
        for cls,m in [(LTMLE,False),(SDR,False),(LTMLE,True),(SDR,True)]:
            base = fit(d,cls,False,m)
            test = fit(d,cls,True,m)
            if m:
                assert bits(base)==bits(test)
                projected[cls.__name__,tuple(e.inference for e in base.estimates.values())]+=1
            else:
                oracle = fit(deleted,cls,False)
                assert status(test)==status(oracle), (i,status(test),status(oracle))
                assert test.estimates.keys()==base.estimates.keys()
                delta=max(delta,max(abs(e.psi-oracle.estimates[k].psi) for k,e in test.estimates.items()))
                if i==7:
                    print(cls.__name__,status(base),status(test),flush=True)
            assert bits(fit(positive,cls,False,m))==bits(fit(positive,cls,True,m))
        print(i,delta,process_time()-start,flush=True)
    print(projected)
