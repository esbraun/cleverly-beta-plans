"""Run in fresh processes with OPENBLAS_CORETYPE Haswell, Haswell, Nehalem, then compare."""
from pathlib import Path
import pickle,sys
root=Path(__file__).parent
def path(k,i): return root/f"kernel-{k}-{i}.tmp"
if sys.argv[1]=="compare":
    def load(k): return sum([pickle.loads(path(k,i).read_bytes()) for i in range(12)],[])
    a=load(1)
    for b in (load(2),load(3)):
        assert len(a)==len(b)==144
        print(sum(x[2]==y[2] for x,y in zip(a,b)),max(abs(x[j]-y[j]) for x,y in zip(a,b) for j in (0,1)))
else:
    from routes import *
    from threadpoolctl import threadpool_info
    print([(x.get("architecture"),x["num_threads"]) for x in threadpool_info()])
    for i in range(12):
        dest=path(sys.argv[1],i)
        if dest.exists(): continue
        g=np.random.default_rng([408997,i])
        z=law([408997,i],p=(.5,1.))
        z["wt"]=g.uniform(.5,2,len(z))
        r=seeded(z,"hazard",weights="wt")
        dest.write_bytes(pickle.dumps([(e.psi,e.plugin_std_error,e.influence_curve.tobytes()) for e in r.estimates.values()]))
        print(i,end=" ",flush=True)
