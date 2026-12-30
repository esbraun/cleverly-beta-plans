import pandas as pd
from scipy.stats import beta
p="tmle/tests/canonical/score_assessment/"
r=pd.read_parquet(p+"property-replicates.parquet",columns=["cell","covered","estimate","std_error","truth"])
c=pd.read_csv(p+"comparison.csv")
t=pd.read_csv(p+"properties.csv")
for name,g in c[c.group.str.contains("crr")].groupby("group"):
 m=int(g.reduced_fits.max())
 b=t[t.cell.str.startswith(name+"_")]
 a=[]
 for x in b.itertuples():
  y=r[r.cell==x.cell]
  n=len(y)
  if x.property=="bias":
   a.append((.25-max(abs(x.bias_ci_lower),abs(x.bias_ci_upper))/x.empirical_se,.006*m/n))
  else:
   k=y.covered.sum()
   a.append((beta.ppf(.005,k-m,n-k+m+1),beta.ppf(.995,k+m+1,n-k-m),x.se_ratio_ci_lower,x.se_ratio_ci_upper,(abs(abs(y.estimate-y.truth)/y.std_error-1.959964)<3e-6).sum()))
 print(name,len(a),m,[round(float(f(z)),6) for f,z in zip([min,max,min,max,sum],zip(*a))])
