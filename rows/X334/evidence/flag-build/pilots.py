from pathlib import Path
import sys, warnings, inspect, csv
import numpy as np
import cleverly
out=Path(__file__).parent
assert Path(cleverly.__file__).resolve()==Path.cwd()/"src/cleverly/__init__.py"
print(Path.cwd().name,"src/cleverly/__init__.py")
sys.path.insert(0,str(out.parent))
import flag_cells,flag_probe
from tests.studies import canonical_hazard_time_varying_multinode as h
from tests.studies.hazard_time_varying_multinode_properties import iterated_fit
from cleverly.longitudinal.estimator import _refit_bound
warnings.filterwarnings("ignore")
exec(inspect.getsource(flag_cells.one).split("    bare=")[0]+"    return e,t\n",flag_cells.__dict__)
def read(e,t):
    se=e.variance**.5
    assert bool(e._flag)==bool(e._added) and (not e._flag or e._flag in e.support.reason)
    return e.psi,se,e.std_error,e._hidden_factor,int(bool(e._flag)),int(e.ci[0]<=t<=e.ci[1]),e.support.label
def generate(kind,i):
    if kind=="hazard":
        key="hazard/multinode/2000"
        draw,fit=flag_probe.cells()[key]
        d,truth=draw(int(np.random.SeedSequence([3340016,sum(map(ord,key)),i]).generate_state(1)[0]))
        r=fit(d)
        for label in ("rule","policy"):
            name=h.contrast_name(label,3)
            yield ("multinode_"+label,i,*read(r[name],truth[name]))
    else:
        yield (kind,i,*read(*flag_cells.one(kind,i)))
if __name__=="__main__":
    for arg in sys.argv[1:]:
        kind,n=arg.split("/")
        if kind=="replay":
            for i in range(int(n)):
                d,_=h.draw_from_seed("multinode",2000,86200+i)
                fit=iterated_fit("multinode",d)
                r=_refit_bound(fit,fit.repeats[0],(.05,1.))
                for l in ("rule","policy"):
                    name=h.contrast_name(l,3)
                    a,b=fit[name],r.estimates[name]
                    if bool(a._flag)!=bool(b._flag):
                        print(i,l,a._hidden_factor,b._hidden_factor,a.support.label,b.support.label)
            continue
        with (out/(kind+n+".csv")).open("w",newline="") as f:
            w=csv.writer(f,lineterminator="\n")
            w.writerow("cell,rep,psi,bare,se,factor,flag,cover,label".split(","))
            for i in range(int(n)):
                w.writerows(generate(kind,i))
                if i%20==0:print(kind,i);f.flush()
        import pandas as pd
        for label,data in pd.read_csv(f.name).groupby("cell"):
            print(label,len(data),data.flag.mean(),(data.se/data.bare).mean(),data.se.mean()/data.bare.mean(),data.cover.mean())
