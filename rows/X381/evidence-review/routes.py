from both import *
from tests.unit.test_score_assessment_tmle import six
from scipy.stats import t
f,D,d=six()
for mod in (base,ec):
 for u in (1e-12,1.,1e12):
  a=mod.score_assessment(f,D,{"S":u*d.S},scale="log_ratio")
  print(u,a.span["rank"],a[B].psi*u,a[B].plugin_std_error*u)
s=pattern(1200,0.,1.)
for mode in ("constant","empty","zero","few"):
 d=frame(s)
 if mode=="constant":d.loc[(s==1)&(d.A==0),"Y"]=1
 if mode=="empty":d.loc[s==1,"A"]=1
 if mode=="zero":d.loc[d.psu<4,"wt"]=0
 if mode=="few":d["psu"]%=10
 for fn in versions(d,cluster="psu",**({"weights":"wt"} if mode=="zero" else {})):
  for u in (1.,1e-12):
   try:
    a=fn(S=s*u)
    print(mode,u,[(e.inference,e.reference_df,e.deciding_df,round(e.psi*v,6),round(e.plugin_std_error*v,6),round(e.score_offset*v,10),np.max(abs(e.influence_curve[d.wt==0]),initial=0)) for e,v in [(a[I],1),(a[B],u)]])
   except Exception as err: print(str(err)[:70])
for seed in range(3):
 d=frame(s,seed=seed)
 for fn in versions(d):
  a=fn(S=d.W,Z=(np.arange(len(s))%60==0).astype(float))
  print(seed,a.status,a.compared.status,a.compared["calibration[Z]"].support.label)
