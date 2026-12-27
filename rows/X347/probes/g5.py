import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
import cleverly.longitudinal.sequential as q
W=np.where; g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
c=panel(g,n,[W(f,1.,.2),np.full(n,.2)])
# zero-weight followers survive node 1
d=pd.DataFrame(dict(W=w,A=a,wt=1.,Y1=(c[:,0]>0)*1,Y2=(c[:,1]>0)*1)); z=np.flatnonzero(f)[:20]; d.loc[z,"wt"]=0.; d.loc[z,["Y1","Y2"]]=0; d.loc[z[:5],"Y2"]=1
go("zero-weight survivors",d,{"rule":rule,"ctl":0},"ctl",[1,2],["Y1","Y2"],fx=dict(weights="wt"))
old=q._rule_hint
q._rule_hint=lambda p,dd,r,t: "" if t>len(getattr(p.regimen,"plan",())) else old(p,dd,r,t)
d2=pd.DataFrame(dict(W=w,A=a,Y1=(c[:,0]>0)*1,Y2=(c[:,1]>0)*1))
go("guard",d2,{"rule":rule,"ctl":0},"ctl",[2],["Y1","Y2"],("off","iter"))
import traceback
os.environ["X347"]="off"
try: mk({"rule":rule,"ctl":0},"ctl",[2]).fit(d2,outcome=["Y1","Y2"],treatment="A",baseline=["W"])
except Exception: print(traceback.format_exc()[-1500:])
