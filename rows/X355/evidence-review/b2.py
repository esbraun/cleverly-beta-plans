"""B2: the attached components of a contrast against the reported means."""
from common import *
for nm,opt in MODELS.items():
  for v in ("influence_curve",):
    r=late_fit({"late":late_plan(),"never":0},reference="never",horizons=[1,2,3],variance=v,**opt)
    e=r["ate_regimen[late vs never @ t=3]"]; c=e.components
    print(nm,v,e.inference,e.support.label, None if c is None else (c[0].inference,c[0].support.label,c[0].ci,c[0].unseen,"| reported",r[c[0].name].inference,r[c[0].name].support.label))
    s=str(r.summary()); print("  0.194 or .24x limit in summary:", "0.1946" in s or "0.2414" in s)
f=table({(0,0):2000,(1,0):880,(1,1):120},seed=2)
r=quiet(lambda:LTMLE({"q":DynamicRegimen("q",(drawn(lambda h:share_of(.5,h),"a"),drawn(lambda h:share_of(.03,h),"b"))),"both":1},reference="both",**settings(**(ITERATED|{"treatment_learner":DummyClassifier()}))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"]))
e=r["ate_regimen[q vs both]"]; print("shown contrast",e.inference,e.ci,"component",e.components[0].inference,e.components[0].ci,"mean",r["ey_regimen[q]"].inference)
from dataclasses import replace
e2=replace(e,components=tuple(r[c.name] for c in e.components)); print("after rebuilding",e2.ci==e.ci,e2.ci)
print("clusters: the status of a mean and of its attached copy, on a fit without this row's rule")
fr=late_start(1000); fr["id"]=np.arange(len(fr))%12
r=late_fit({"a":1,"never":0},fr,reference="never",horizons=[1,3],id="id")
e=r["ate_regimen[a vs never @ t=3]"]; print([(c.name,c.inference,c.support.label,r[c.name].inference,r[c.name].support.label) for c in e.components or ()])
fr["id"]=np.where(np.arange(len(fr))<990,0,1+np.arange(len(fr))%9)
r=late_fit({"a":1,"never":0},fr,reference="never",horizons=[1,3],id="id")
e=r["ate_regimen[a vs never @ t=3]"]; print([(c.name,c.inference,c.support.label,r[c.name].inference,r[c.name].support.label,) for c in e.components or ()])
