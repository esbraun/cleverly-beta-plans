"""Median rule against a formula of my own, in both trees. args: out start stop"""
import sys,warnings,json; warnings.filterwarnings("ignore")
import numpy as np
import importlib.util
import cleverly
spec=importlib.util.spec_from_file_location("screen","tests/studies/policy_difference_interval.py"); S=importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
out={}
built=hasattr(cleverly.inference.influence.ParameterEstimate,"_checked_difference")
if len(sys.argv)>4: cleverly.inference.influence.ParameterEstimate._split_variance=property(lambda s:s.variance)
print(cleverly.__file__,built)
for j in range(4):
  for law in range(3):
    for i in range(int(sys.argv[2]),int(sys.argv[3])):
        f=S.fresh(np.random.default_rng([991,i,j,law]),j,law)
        for k,e in sorted(f.estimates.items()):
            ps=[d.estimates[k] for d in f.repeats]
            row=dict(psi=float(e.psi),se=float(e.std_error),ci=[float(x) for x in e.ci],p=float(e.pvalue),sup=str(e.support.label),inf=str(e.inference),lev=None if e.leverage is None else float(e.leverage.multiplier),skewt=bool(e.reads_skew_t),flag=e._flag,
              split=[[float(p.psi),float(p.std_error),*map(float,p.ci),str(p.support.label)] for p in ps])
            if built and k.startswith("ate"):
                V=np.array([p.variance for p in ps]);T=np.array([p._added for p in ps]);x=np.array([p.psi for p in ps]); m=np.median(x)
                row["err"]=float(e.std_error**2/np.median(V+T+(x-m)**2)-1); row["T"]=T.tolist()
                c=S.control(e,ps); row["main"]=[float(c.std_error),*map(float,c.ci)]
                c=S.control(ps[0],ps[:1]); row["main1"]=[float(c.std_error),*map(float,c.ci)]
            out[f"{j}.{law}.{i}.{k}"]=row
json.dump(out,open(sys.argv[1],"w"))
