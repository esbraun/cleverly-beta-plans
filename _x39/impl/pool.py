import json, glob, re, warnings; warnings.simplefilter("ignore")
import pandas as pd, numpy as np
import tests.long_horizon_pilots as P
from tests import long_horizon_design as D
root = P.default_scratch() / "x39-pilots" / P.key()
tb = P._read_sample(root, "truth_boot")
tr = pd.read_csv(str(root/"merged/truth.csv.gz")); tr["failure"]=tr["failure"].fillna("")
def lab(s): return str(s).split("|")[1]
tb["label"]=tb.stream.map(lab); tr["label"]=tr.stream.map(lab)
# same seeds?
a=tb[(tb.label=="S2:categorical_k3")&(tb.estimand=="ey_regimen[low]")].set_index("replicate").estimate
b=tr[(tr.label=="S2:categorical_k3")&(tr.estimand=="ey_regimen[low]")]
print("truth n values", b.n.unique(), "replicates", b.replicate.min(), b.replicate.max())
b=b.set_index("replicate").estimate
j=a.index.intersection(b.index); print("shared reps", len(j), "max abs diff", float((a[j]-b[j]).abs().max()) if len(j) else None)
# k5 extension
ident = next(s for s in tb.stream.unique() if "S2:categorical_k5|" in s)
rows=[]
for path in glob.glob("/home/claude/x39-bt/derived_S2_categorical_k5/*.json"):
    r = int(re.findall(r"(\d+)\.json", path)[0])
    for est,(lo,hi,truth,psi,se) in json.load(open(path)).items():
        rows.append(dict(label="S2:categorical_k5",replicate=r,estimand=est,truth=truth,estimate=psi,covered=int(lo<=truth<=hi),failure=""))
ext=pd.DataFrame(rows); print("extension rows", len(ext))
gated=set(D.gated_rows())
cols=["label","replicate","estimand","truth","estimate","covered","failure"]
tb2=tb[cols].copy(); tb2["src"]="boot"
tr2=tr[cols].copy(); tr2["src"]="wald"; tr2["replicate"]+=100000
ext["src"]="ext"
declared={(st,sc.name):sc.n for st in D.STUDIES for sc in D.scenarios(st)}
tr=tr[[int(n)==declared[tuple(l.split(":",1))] for l,n in zip(tr.label,tr.n)]]
tr2=tr[cols].copy(); tr2["src"]="wald"; tr2["replicate"]+=100000
allf=pd.concat([tb2,tr2,ext[cols+["src"]]]); allf=allf[allf.failure==""]
for study in ["S1","S2","S3"]:
    vals=[];low=[]
    for (l,e),g in allf[allf.label.str.startswith(study+":")].groupby(["label","estimand"]):
        sc=l.split(":",1)[1]
        if (study,sc,e) not in gated: continue
        err=g.estimate-g.truth; c=g.covered.mean(); b=err.mean()/err.std()
        vals.append((c,b)); low.append((c,len(g),l,e))
    pick=P._ladder_pick(lambda R: float(np.prod([D.truth_row_pass(min(c,0.9999),abs(b),R) for c,b in vals])), P.TRUTH_LADDER)
    low.sort(); print(study, len(vals), "rows, R", pick, "lowest", [(round(c,4),n,l,e) for c,n,l,e in low[:3]])
