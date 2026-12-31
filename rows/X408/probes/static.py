"""Development, static hazard under IID random treatment conditional on full.
Fixed balanced W. Draw A|no survivor treated, then time|A, then cause."""
from routes import *
from time import perf_counter
path=Path(__file__).with_suffix(".out")
done=len(path.read_text().splitlines()) if path.exists() else 0
for batch in range(done,60):
    n=600 if batch<30 else 100
    t=process_time()
    vals=[]
    for i in range(100):
        g=np.random.default_rng([408014,batch,i])
        s=6/n
        a=g.random(n)<(1-s)/(2-s)
        first=g.random(n)<np.where(a,.5/(1-s),.1)
        last=first|a|(g.random(n)<.2)
        p=g.random(n)<.5
        z=pd.DataFrame(dict(W=np.repeat([0,1],n//2),A=a,P1=p&first,P2=p&last,Q1=~p&first,Q2=~p&last)).astype(int)
        assert (a&~first).any()
        r=seeded(z,"hazard",regimens=one)
        with proto.setting("off"): e=total(r)
        assert not total(r).supplies_inference
        vals.append([e.supplies_inference,e.supplies_inference and e.ci[0]<=1-s<=e.ci[1],r.converged,e.plugin_std_error])
    with path.open("a",newline="\n") as fh:
        print(batch,n,*np.sum(vals,0)[:3].astype(int),min(x[3] for x in vals),max(x[3] for x in vals),process_time()-t,file=fh)
