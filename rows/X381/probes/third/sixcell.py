"""The second attempt's own simulation (wrong Q, known g), with the centred risk columns."""
import sys, numpy as np
sys.path[:0]=[str(p) for p in (__import__("pathlib").Path(__file__).resolve().parents[1],__import__("pathlib").Path(__file__).resolve().parent)]
import inspect, log_rate as L
from coverage3 import change
src=inspect.getsource(L.grouped); a="    risk = np.logaddexp(0.,u*s[:,None]*[1.,-1.])/max(1.,u*max(s))\n"; assert a in src
exec(src.replace(a,"    risk = np.column_stack([change(u*mean,u*(s-mean)),change(-u*mean,-u*(s-mean))])/(u*sd)\n"),L.__dict__|dict(change=change),ns:={})
G=ns["grouped"]; R,k=int(sys.argv[1]),int(sys.argv[2])
for n in (4800,38400):
    draws=np.random.default_rng([381,30,n,k]).multinomial(n,L.p.ravel(),size=R).reshape(-1,6,2,2)
    x=np.array([[G(c,L.wrong,u)[:2] for u in L.units] for c in draws]); np.save(f"six_{n}_{k}.npy",x-[L.truth[1],0])
