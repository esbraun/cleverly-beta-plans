from sweep import *
from cleverly.data import *
seen=set()
import signal
def boom(*a): raise TimeoutError()
signal.signal(signal.SIGALRM, boom)
part=int(sys.argv[1])
rows=[c for c in CASES if re.match(r"G", c.row)]
for i,c in enumerate(rows):
    if i%2!=part or c.row in seen: continue
    seen.add(c.row); t0=time.time()
    try:
        signal.alarm(8); e,d,k=study_fit(c)
    except BaseException as x: signal.alarm(0); print("skip",c.row,type(x).__name__,str(x)[:60]); continue
    if type(e).__name__ in("SDR","IPSI"): signal.alarm(0); continue
    for n in (None,300,150):
        try:
            signal.alarm(8); N=len(d) if hasattr(d,'iloc') else d.n
            if n and n>=N: continue
            dd=d if n is None else (d.iloc[:n] if hasattr(d,'iloc') else d.subset(np.arange(n)))
            t0=time.time(); r=fit(e,dd,k); o=check(f"{c.row} {type(e).__name__} n={n or N}",r,t0)
        except BaseException as x: print("  fail",c.row,n,type(x).__name__,str(x)[:90],flush=True)
        finally: signal.alarm(0)
