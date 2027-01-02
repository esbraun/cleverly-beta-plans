import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
from tests.studies import mar_hidden as s
from unittest.mock import patch
from cleverly.estimators import TMLE
orig=TMLE.fit; keep=[]
def fit(self,*a,**k):
    f=orig(self,*a,**k); keep.append(f); return f
with patch.object(TMLE,"fit",fit):
    for i in range(1000,1006):
        keep.clear(); s.one(4,i,True); f=keep[1].single(); g=keep[0].single(); e=f["ey1"]; o=g["ey1"]
        print(i,"n",round(e.psi,3),"se",round(e.std_error,3),"old",round(o.std_error,4),"ci",[round(float(x),2) for x in e.ci],"old",[round(float(x),3) for x in o.ci],"half/se",round((e.ci[1]-e.ci[0])/2/e.std_error,2),e.inference, e.interval_scale)
