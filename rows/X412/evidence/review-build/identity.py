import warnings;warnings.filterwarnings("ignore")
import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
from cleverly.validation import interval_check as ic
from tests.unit._capability_sweep_support import KINDS
import collections
c=collections.Counter()
for k in KINDS:
    try: r=KINDS[k].build()
    except Exception as e: print("BUILD",k,e); continue
    es=getattr(r,"estimates",{})
    for n in list(es)[:40]:
        f=ic.interval_check_refusal(r,n)
        c["refused" if f else "accepted"]+=1
        if f: print("ref",k,n,f.condition[:60]) if n==next(iter(es)) else 0; continue
        q=r.estimator.refit(r.data)
        b=q[n] if n in q else None
        a=es[n]
        same = b is not None and a.psi==b.psi and a.supplies_inference==b.supplies_inference and tuple(a.ci)==tuple(b.ci) and a.alpha==b.alpha
        print("ACC",k,n,type(r.estimator).__name__,"same" if same else ("DIFF",a.psi,a.ci,b and (b.psi,b.ci)))
print(c)
