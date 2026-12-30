import pandas as pd,re,glob
from scipy.stats import beta
p=pd.read_csv("/tmp/w/tmle/tests/canonical/few_cluster_point_estimands/properties.csv",low_memory=False).query("role=='positive'")
for f in sorted(glob.glob("/tmp/w/rep/pt_*.out")):
    for l in open(f):
        m=re.match(r"(\S+) (\S+) (\d+) 400 (ate_regime\[.*?\]).*loss ([\d.]+)",l)
        if not m or float(m[5])<.02: continue
        q=p[p.cell.str.startswith(f"{m[2]}-regime-{m[4]}__{m[1]}__j{m[3]}__")|p.cell.str.startswith(f"{m[2]}-regime-{m[4]}__{m[1]}__j0{m[3]}__")]
        for r in q.itertuples():
            c=r.coverage-float(m[5]); k=round(c*r.replicates); print(m[1],m[2],m[3],m[4],"n",r.replicates,"today %.4f lower %.4f | rule %.3f lower %.3f"%(r.coverage,r.coverage_ci_lower,c,beta.ppf(.005,k,r.replicates-k+1)))
