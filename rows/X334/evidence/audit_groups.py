"""Which registered groups can lose a verdict when their interval gets wider? Every difference that takes MOVER in the committed refit records
is judged alone, by its study's own rule (`asymmetric_audit._judge`), at the factors below and at an endless width (every truth covered, no
null rejected). Judged are the groups with r above .3, and those with a lower r whose name says that a policy is not static (POLICY). A group whose verdict stands at an endless width needs no refit: the new rule contains Wald. Run from the library's root, in a
full checkout. Writes audit-groups.csv: study, group, r over the recorded fits, smallest factor that turns a verdict (inf: only the endless
width does), replicates."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
from pathlib import Path
import numpy as np,pandas as pd
from multiprocessing import get_context
from tests.studies.evidence import asymmetric_audit as A
from tests.studies.evidence.registry import registered
POLICY="coin|mix|taper|respond|switch|price|pricing|p4|a1 vs a0|rule|dynamic|continue|tilt|mtp|P_[A-D]|both_rd|step_down"
REF=Path("tests/canonical/asymmetric-refit");OUT=Path(__file__).resolve().parent/"audit-groups.csv"
def one(slug):
    D=[pd.read_csv(p) for p in (REF/slug).glob("*.csv") if p.name in("scope.csv","refits.csv","settle.csv")]
    if not D: return []
    D=pd.concat(D);D=D[D["scale"]=="mover"] if "scale" in D else D[:0]
    if D.empty: return []
    rr=D.groupby("group").correlation.median();rr=rr[(rr>.3)|rr.index.str.contains(POLICY)|(slug=='deterministic-regimes')|((slug=='separable-effects')&(rr>.02))]
    if rr.empty: return []
    rec=[x for x in registered() if x.slug==slug]
    if not rec: return []
    st=A._load(rec[0]);by={g.key:g for g in st.groups};z=A._z(rec[0].margins.alpha if hasattr(rec[0].margins,"alpha") else .05);out=[]
    for k,m in rr.items():
        if k not in by: out.append((slug,k,m,"no rows",0));continue
        g=by[k];first=""
        for f in(np.inf,1.02,1.05,1.1,1.25,1.5,2.,3.):
            try: c,rj=A.widened_verdicts(g,z,1e9 if f==np.inf else f)
            except Exception as e: first="error "+type(e).__name__;break
            turns=A._moved(g,c,rj) and bool(A._judge(st,{k:(c,rj)},by))
            if f==np.inf and not turns: break
            if turns:
                first=f
                if f!=np.inf: break
        out.append((slug,k,m,first,len(g.rows)))
    print(slug,len(out),flush=True);return out
if __name__=="__main__":
    s=sys.argv[1:] or sorted(p.name for p in REF.iterdir())
    with get_context("spawn").Pool(4) as p: T=pd.DataFrame([y for x in p.imap_unordered(one,s) for y in x],columns="study group median_r smallest_factor replicates".split())
    if not sys.argv[1:]: T.sort_values(["study","group"]).to_csv(OUT,index=False,float_format="%.3f")
    print(T.assign(can=T.smallest_factor.astype(str)!="").groupby("can").size().to_dict());print(T[T.smallest_factor.astype(str)!=""].groupby("study").size().to_string())
