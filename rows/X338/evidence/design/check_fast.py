import numpy as np,sys; sys.path.insert(0,".")
import fast as F
from tests.studies import _msm_cumulative_bound_law as law, msm_cumulative_bound as st
for key,des,plans,b,names in [("E1",F.dose,F.plans4,.055,["1","dose"]),("C4",F.four,F.plans4,.12,list(law.ARMS)),("C1",F.strat,[(0,0),(1,1)],.08,list(law.terms("C1")))]:
  for i in (1,2):
    d,s,l=law.seeds(key,0,i); fr=law.draw(key,np.random.default_rng(d)); r=st.pair(key,i,0)
    c=np.zeros((1,2,3,2,2,2,2)); np.add.at(c[0],(fr.S,fr.W+1,fr.A1,fr.L2,fr.A2,fr.Y),1)
    o=F.fitF(c,des,plans,b,len(fr)); z=F.fitF(c,des,plans,1e-6,len(fr))
    e=0
    for j,nm in enumerate(names):
        v=r["bounded"]["values"][f"msm_regimen[{nm}]"]; u=r["reference"]["values"][f"msm_regimen[{nm}]"]
        e=max(e,abs(o[0][0,j]-v["psi"]),abs(o[1][0,j]-v["se"]),abs(o[2][0,j]-v["R"]),abs(o[3][0,j]-v["H"]),abs(z[1][0,j]-u["se"]))
    print(key,i,"max abs difference to library",e)
for i in (1,2,3):
    d,s,l=law.seeds("Mix",0,i); fr=law.draw("Mix",np.random.default_rng(d)); r=st.pair("Mix",i,0)
    ns=np.array([[(fr.S==k).sum() for k in range(3)]],float); T=fr[fr.A1==1]; nt=np.array([[(T.S==k).sum() for k in range(3)]],float)
    m=np.array([[T.Y[T.S==k].mean() for k in range(3)]]); ss=np.array([[((T.Y[T.S==k]-m[0,k])**2).sum() for k in range(3)]])
    o=F.mixfit(nt,ns,m,ss,5000,.4); z=F.mixfit(nt,ns,m,ss,5000,1e-6)
    v=r["bounded"]["values"]["msm_regimen[always]"];u=r["reference"]["values"]["msm_regimen[always]"]
    print("Mix",[float(x[0]) for x in o],[v[k] for k in("psi","se","R","H")],z[0][0],u["psi"],z[1][0],u["se"])
