"""smb.py N SCALE WRONG FOLDS REPS I K: the model check on a true structural model, with the outcome model right or wrong"""
import sys,os; sys.path.insert(0,'.')
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
os.environ["CLEVERLY_NUM_THREADS"]="1"
import warnings; warnings.simplefilter('ignore')
import numpy as np,pandas as pd
import tests.unit.test_structural_model_check as t
from cleverly.longitudinal import structural as m
N,SC,WR,F,RP,I,K=sys.argv[1:]; N=int(N);SC=float(SC);WR=int(WR);F=int(F);RP=int(RP);I=int(I);K=int(K)
if WR:
    G=t.GLM; t.GLM=lambda **k: G(**({**k,"interactions":1} if k.get("family")=="gaussian" else k))
keep=[]; real=m.clips_materially
def spy(f): keep.append(f); return False
m.clips_materially=spy
T={"r11":1+.25+.5+.2+.6,"r10":1+.25,"r01":.5+.2}
rows=[]
for s in range(I,RP,K):
    keep.clear()
    try: c=t._fit(t._draw(N,7000+s,SC),F,s).check_model(q_bounds=(-12.,16.),n_splits=3)
    except Exception as e: print(repr(e)[:200],flush=True); continue
    f=keep[0]; E=[(k,e) for k,e in f.estimates.items() if k.startswith("ate")]
    b=max(abs(e.omitted_curve.mean())/e.plugin_std_error if e.omitted_curve is not None else 0 for _,e in E)
    rows.append(dict(p=float(c.pvalue),R=min(e.bound_ratio for _,e in E),b=b,clip=max(f._max_truncated(x)[0] for x in f.fits.values()),t=c.tested,r01=[e.psi for k,e in E if "r01" in k][0]))
pd.DataFrame(rows).to_parquet(f"/tmp/census/smb/{N}_{SC}_{WR}_{F}_{I}.parquet")
