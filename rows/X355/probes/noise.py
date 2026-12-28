"""Three levels at visit 2, all possible, one or two empty by chance after A1=0; learner that returns the truth, or declared probabilities. U, rev 6's U and the move; share withheld under each."""
from base import *; import sys
class G(LogisticRegression):
    def fit(self,x,y,sample_weight=None): self.classes_=np.array(sorted(set(y))); return self
    def predict_proba(self,x):
        x=np.asarray(x)
        if x.shape[1]==1: p=np.full(len(x),.9); return np.c_[1-p,p]
        return np.where((x[:,1]==0)[:,None],P0,P1)[:,self.classes_.astype(int)]
P0=np.array([.55,.4,.05]); P1=np.array([.3,.4,.3])
F=lambda *x:Incremental({i:float(v) for i,v in enumerate(x)})
def law(s,n=300):
    g=np.random.default_rng(s); w=np.arange(n)%2; a=(g.random(n)<.9).astype(int); pr=np.where((a==0)[:,None],P0,P1); b=(g.random(n)[:,None]>pr.cumsum(1)).sum(1)
    return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=(g.random(n)<.3).astype(int),p1=.9,p0=.1,q0=pr[:,0],q1=pr[:,1],q2=pr[:,2]))
for f in ((1,1,20),(1,6,2),(1,1,1),(1,.2,1)):
  for known in (False,True):
    R=[]
    for s in range(200):
        d=law(s); emp=[(0,l) for l in range(3) if not ((d.A1==0)&(d.A2==l)).any()]
        if not emp: continue
        if len(R)>=12: break
        kw=dict(treatment_probabilities={"A1":{1:"p1",0:"p0"},"A2":{0:"q0",1:"q1",2:"q2"}}) if known else {}
        z.KNOWN.clear(); z.KNOWN.update({1,2} if known else ()); old.KNOWN.clear(); old.KNOWN.update(z.KNOWN)
        o=moves(d,DynamicRegimen("q",(Incremental(.2),F(*f))),emp,tl=G(),**kw); R.append((o["U"],o["rev6"],o["move"],o["B"],o["Brev6"],o["Bmove"]))
    R=np.array(R); print("factors",f,"declared" if known else "learner = truth","fits",len(R),"mean U",R[:,0].mean().round(4),"rev6",R[:,1].mean().round(4),"move",R[:,2].mean().round(4),"largest |U-move|",np.abs(R[:,0]-R[:,2]).max().round(4),"rev6",np.abs(R[:,1]-R[:,2]).max().round(4),"withheld",(R[:,3]>=.5).sum(),"rev6",(R[:,4]>=.5).sum(),"by the move",(R[:,5]>=.5).sum(),flush=True)
