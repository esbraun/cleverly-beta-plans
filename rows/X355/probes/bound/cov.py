import sys; from c import *; import c
def shift2(data,pl,f):
    """per cell the larger of the two ends: the prediction's part with the weight before or after the bound, the treatment term always after it"""
    Wr={}; n=data.n; ow=np.asarray(data.weights,float); ow=ow/ow.mean(); base=z.cells_steps(data,pl,f); o=z.raw
    z.raw=lambda ff,j: np.where(np.asarray(ff.steps[j-1].clever)!=0,ff.steps[j-1].clever,0.); bd=z.cells_steps(data,pl,f); z.raw=o
    q=np.zeros; t=0.; KN=z.KNOWN
    z.KNOWN=set(range(1,20)); ra=z.cells_steps(data,pl,f); z.raw=lambda ff,j: np.asarray(ff.steps[j-1].clever); ba=z.cells_steps(data,pl,f); z.raw=o; z.KNOWN=KN
    for (k,code,a,s),(_,_,_,x),(_,_,_,y) in zip(bd,ra,ba):
        lo=np.bincount(code,weights=ow*s)/n; hi=np.bincount(code,weights=ow*(s+x-y))/n; v=np.maximum(abs(lo),abs(hi)); t+=v[v>1e-12].sum()
    return t
half=Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"half",density_kind="known")
def s1(s,n,p,pi,jump):
    g=np.random.default_rng(s); w=g.integers(0,2,n); a=(g.random(n)<1-p).astype(int); b=(g.random(n)<np.where(a==0,pi,.5)).astype(int)
    q=.2+.05*w+jump*((a==0)&(b==1)); return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=(g.random(n)<q).astype(int)))
def s1true(pi,jump): return .225+.5*pi*jump
class Tr(ClassifierMixin,BaseEstimator):
    PI=None
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=np.inf,max_iter=1000).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x):
        x=np.asarray(x); p=self.m.predict_proba(x)[:,1]
        if x.shape[1]==2: p=np.where(x[:,1]==0,Tr.PI,.5)
        return np.c_[1-p,p]
if __name__=="__main__":
  n,p,pi,jump=int(sys.argv[1]),*map(float,sys.argv[2:5]); N=int(sys.argv[5]); Tr.PI=pi; tr=s1true(pi,jump); R=[]
  for od in (1.,2.):
   T_=.225+.5*(od*pi/(od*pi+1-pi))*jump
   for tn,tl in (("truth",Tr()),("LR C=1",LogisticRegression())):
    for gb in ("auto",.05,.1):
      k=0; s=0
      while k<N:
        s+=1; d=s1(s,n,p,pi,jump)
        if ((d.A1==0)&(d.A2==1)).any() or (d.A1==0).sum()<3: continue
        k+=1
        r=IPSI({"q":DynamicRegimen("q",(half,Incremental(od)))},outcome_learner=LogisticRegression(C=1e6),pseudo_learner=LinearRegression(),treatment_learner=tl,random_state=0,simultaneous=False,n_folds=1,g_bounds=gb).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"])
        f=next(iter(r.fits.values())); e=next(iter(r.estimates.values())); data=z.CAP["data"]; pl=z.CAP["plans"]["q"]
        psi=f.psi_scaled; K=max(psi*(1-psi),0)**.5/e.plugin_std_error; U=z.shift(z.cells_steps(data,pl,f),data.weights); U2=U
        R.append((od,tn,str(gb),U,U2,U*K,U2*K,U*K<.5,U2*K<.5,psi-T_,e.plugin_std_error,e.ci[0]<=T_<=e.ci[1],e.inference))
  R=pd.DataFrame(R,columns="od learner gb U Ufix B Bfix shown7 shownfix bias se cover inf".split()); print(sys.argv[1:],"P(empty) about",(1-pi)**(n*p),R.inf.unique())
  R["cov_shown7"]=np.where(R.shown7,R.cover,np.nan)
  print(R.groupby(["od","learner","gb"],sort=False)[["U","Ufix","B","Bfix","shown7","shownfix","bias","se","cover","cov_shown7"]].mean().round(4).to_string())
