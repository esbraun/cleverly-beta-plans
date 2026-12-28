import sys; from c import *; import c
from cleverly.longitudinal import *
import cleverly.longitudinal as CL
half=Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"half",density_kind="known")
def dec(x,k): return x[:,1:1+k]
c.DEC=dec; nc=lambda k:k+1
def surv(s,n,p0,wt=True,cens=True):
    """binary, 3 visits, survival with dropout; nobody starts at 3 after (0,1)->0? holes: (0,1,1) and (1,0,0)"""
    g=np.random.default_rng(s); w=g.integers(0,2,n).astype(float); al=np.ones(n,bool); d={"W":w}; a1=(g.random(n)<np.where(w==1,1-p0,.6)).astype(float); H=[a1]
    a2=(g.random(n)<ex(-.4+.6*w+.5*a1)).astype(float); a3=(g.random(n)<ex(-.3+.8*a2-.5*w)).astype(float); a3[(a1==0)&(a2==1)]=0; a3[(a1==1)&(a2==0)]=1
    ev=np.zeros(n,bool); un=np.ones(n,bool)
    for k,a in enumerate((a1,a2,a3),1):
        on=un&~ev; d[f"A{k}"]=np.where(on,a,np.nan); cc=(g.random(n)<(.95-.08*w if cens else 1.)); 
        if k==3 and cens: cc&=~((a1==0)&(a2==0)&(a3==1))   # everybody who takes level 1 after (0,0) is censored
        d[f"C{k}"]=np.where(on,cc,np.where(ev,np.nan,0.)); un=un&(cc|ev); y=g.random(n)<.12+.08*w; ev2=ev|(on&cc&y); d[f"Y{k}"]=np.where(ev2,1.,np.where(un,0.,np.nan)); ev=ev2
    d=pd.DataFrame(d); d["wt"]=g.uniform(.3,1.7,n)*(1+d.W) if wt else 1.; return d
KW=dict(outcome=["Y1","Y2","Y3"],treatment=["A1","A2","A3"],baseline=["W"],censoring=["C1","C2","C3"],weights="wt")
if __name__=="__main__":
  d=surv(1,4000,.05)
  for tn,tl in (("const",DummyClassifier()),("logit",lr())):
    for gb in ("auto",.2):
      for nm,pl in (("tilts 2,.5,3",DynamicRegimen("q",(Incremental(2.),Incremental(.5),Incremental(3.)))),("policy,tilt,natural",DynamicRegimen("q",(half,Incremental(3.),Incremental(1.)))),("tilt,policy,tilt",DynamicRegimen("q",(Incremental(3.),half,Incremental(4.))))):
        try: compare(f"survival {tn} g={gb} {nm}",d,pl,tl,nc,horizon=[2,3],g_bounds=gb,**KW)
        except Exception as x: print(nm,type(x).__name__,str(x)[:300])
