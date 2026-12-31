import sys,pandas as pd
sys.path.insert(0,".")
from tests.studies.policy_ratio_interval import run_key
c,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);rows=[]
for i in range(a,b): rows+=run_key(c,i,smoke=True)
d=pd.DataFrame(rows)
for r,g in d.groupby("read"):
    ok=(g.lost==0)
    print(c,r,"n",len(g),"lost",g.lost.sum(),"wh",g.withheld.sum(),"cov %.3f shown %.3f today %.3f none %.3f"%(g.covered.where(ok).fillna(0).mean() if g.withheld.sum()==0 else g.covered[g.withheld==0].mean(),g.shown_covered.mean(),g.today_covered.mean(),g.none_covered.mean()), "mut %.3f"%g.mutation_covered.mean() if "mutation_covered" in g else "", "len/today %.2f"%(g.length/g.today_length).mean(), dict(g.label.value_counts()), set(g.error.dropna()) if "error" in g else "")
