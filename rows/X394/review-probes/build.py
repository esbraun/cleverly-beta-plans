import warnings; warnings.simplefilter("ignore")
import numpy as np, traceback, itertools
import matplotlib; matplotlib.use("Agg")
import cleverly as c
from tests.unit import test_longitudinal_parameter_names as t
from tests.unit import test_mtp_tuned_caps as tuned, test_separable_effects_law as sep
from cleverly.interventions.policy import Shift
from cleverly.longitudinal.regimen import DynamicRegimen
from cleverly.longitudinal.estimator import LTMLE, SDR
from cleverly.longitudinal._target_descriptors import _regimen_roles
from cleverly.longitudinal._summary import _row
def go(tag,f):
    try: print(tag,"->",f())
    except Exception as e: print(tag,"!!",type(e).__name__,str(e)[:200], traceback.extract_tb(e.__traceback__)[-1][:3])
def views(r):
    str(r); r.summary() if callable(getattr(r,"summary",None)) else None
    rows=[_row(n,r)[1:3] for n in r.estimates]; r.plot(); return sorted(set(rows),key=str)
# 1 fold-average reference and arm, survival, every reader
frame=tuned.lawq.sample(1500,11); cols=tuned.COLUMNS
for ref in ("natural","up"):
    def f(ref=ref):
        p={"natural":DynamicRegimen("natural",(Shift(0.,cap=None),)*2),"up":tuned._regimen("fold_average",label="up")}
        r=LTMLE(p,reference=ref,**tuned._settings(n_folds=2)).fit(frame,**cols)
        return r.config.reference,list(r.estimates),views(r)
    go("tuned ref "+ref,f)
panel=t.make_longitudinal_survival(n=140,seed=0)[0]
# 2 colliding text, no restriction: every reader, raw and study, both families
for rev in (0,1):
    go("raw %d"%rev,lambda:views(LTMLE(t._plans(t.LABEL,rev),**t.OPTS).fit(panel,**t.COLS)))
    s=c.CausalStudy(panel,design=c.LongitudinalTreatment(**t.COLS))
    for T in (c.RegimeMean,c.RegimeContrast):
        go("study %s"%T.__name__,lambda:views(s.estimate(T(t._plans(t.LABEL,rev),reference="never"),**t.OPTS)))
# 3 separable with a colliding text and no restriction
d=sep._data()
go("separable",lambda:views(sep._ltmle(regimens={"never":0,"always":1,t.LABEL:sep.SEPARABLE}).fit(d)))
go("separable restricted",lambda:len(sep._ltmle(regimens={"never":0,"always":1,"s vs u":sep.SEPARABLE},restricted_horizons=(2,)).fit(d).restricted_index))
# 4 guard against an exhaustive own enumeration of written keys: labels, reference, causes
from cleverly.exceptions import DataError
from types import SimpleNamespace as N
rng=np.random.default_rng(0); pool=["a","b","a vs b","b vs a","a vs b vs a","b vs a vs b","a vs a","c","c vs a vs b"]
bad=0;pos=0
for _ in range(4000):
    k=rng.integers(1,6); L=list(rng.choice(pool,k,replace=False)); m=int(rng.integers(1,k+1)); R=L[int(rng.integers(0,m))]
    causes=[(None,),("x",),("x","y")][rng.integers(0,3)]
    keys=[(h,l,cz,n) for n in (2,3) for h,cs in (("rmst",(None,)),("rmtl",causes)) for cz in cs for l in L]+[(h,f"{l} vs {R}",cz,n) for n in (2,3) for h,cs in (("rmst",(None,)),("rmtl",causes)) for cz in cs for l in L if l!=R]
    want=len(set(keys))<len(keys)
    regs=[N(label=l) for l in L[:m]]
    e=LTMLE({"a":0},restricted_horizons=(2,3)); e.reference=R
    try: e._check_grid_names(N(cause_labels=tuple(x for x in causes if x),n_times=3,time_grid=None),regs,L[:m],[N(label=l) for l in L[m:]]); got=False
    except DataError: got=True
    bad+=got!=want; pos+=want
print("enumeration disagreements",bad,"of 4000, clashes",pos)
