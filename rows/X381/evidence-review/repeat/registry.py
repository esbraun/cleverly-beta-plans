from sweep import *
from cleverly import CausalStudy,PointTreatment,ConditionalContrast
from cleverly.bases import Modifiers
d=frame(pattern(500,0.,1.),seed=381);d.loc[::5,"wt"]=0
curve=.3*d.W.to_numpy();on=d.wt.to_numpy()>0
for change in [False,True]:
 s=curve.copy()
 if change:s[~on]=9
 study=CausalStudy(d.assign(X=s),design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"),weights="wt"))
 e=study.identify(ConditionalContrast(Modifiers(["S"])))
 e._register_curve(curve)
 try:e._external_score("X",["W"],"external");print("pass")
 except Exception as exc:print(type(exc).__name__)
 print("reject masked",any(np.allclose(s[on],c[on]) for c in e._curves))
