"""zero_rows.py SEED: the degrees of freedom of one structural-nested-mean replicate, with and without rows at rounding level. Run in a cleverly-tmle checkout; SEED >= 0 permutes the rows inside GLM.fit."""
import sys, importlib, numpy as np
import cleverly.inference.influence as I, cleverly
seed=int(sys.argv[1])
real=I.satterthwaite_df
def spy(curve,*,rows=None,centered=True):
    v=real(curve,rows=rows,centered=centered); c=np.abs(np.asarray(curve).ravel()); top=c.max()
    tiny=int(((c>0)&(c<1e-12*top)).sum())
    if tiny: print("m",int((c!=0).sum()),"tiny nonzero",tiny,"max tiny/top",f"{c[(c>0)&(c<1e-12*top)].max()/top:.1e}","zeros",int((c==0).sum()),"df",round(v,4),"df on rows above 1e-12",round(real(c*0+np.asarray(curve).ravel(),rows=c>1e-12*top,centered=centered),4),flush=True)
    return v
for m in list(sys.modules.values()):
    if getattr(m,"satterthwaite_df",None) is real: m.satterthwaite_df=spy
if seed>=0:  # permute the rows inside each GLM.fit, as the plan's exemption does
    from cleverly.learners import glm
    fit=glm.GLM.fit; rng=np.random.default_rng(seed)
    def f(self,x,y,sample_weight=None,**k):
        p=rng.permutation(len(y)); return fit(self,np.asarray(x)[p],np.asarray(y)[p],None if sample_weight is None else np.asarray(sample_weight)[p],**k)
    glm.GLM.fit=f
from tests.studies.evidence.registry import registered
r=next(s for s in registered() if s.slug=="structural-nested-mean")
for m in list(sys.modules.values()):
    if getattr(m,"satterthwaite_df",None) is real: m.satterthwaite_df=spy
R=importlib.import_module(r.runner_module)
for m in list(sys.modules.values()):
    if getattr(m,"satterthwaite_df",None) is real: m.satterthwaite_df=spy
out=R.draw_and_fit(replicates=1,n=r.n,n_jobs=1).rows
d=out[out.estimand.astype(str).str.contains("A2:1.0:intercept")]
print(((d.ci_upper-d.ci_lower)/2/d.std_error).tolist())
