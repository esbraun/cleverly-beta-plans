import sys; from d2 import *
q1=Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"half",density_kind="known")
def lawb(s,n,p,late=0.):
    g=np.random.default_rng(s); w=g.integers(0,3,n); a=(g.random(n)<1-p).astype(int); b=(g.random(n)<.5).astype(int); t=(g.random(n)[:,None]>np.array([.3,.6,1.])[None]).sum(1)
    hole=(a==0)&(b==1)&(t==2); t[hole]=g.integers(0,2,hole.sum())
    return pd.DataFrame(dict(W=w,A1=a,A2=b,A3=t,Y=(g.random(n)<.2+.1*w).astype(int),wt=1.))
if __name__=="__main__":
  c.SAT=sys.argv[1]=="1"
  for n,p in ((2000,.03),):
   d=lawb(3,n,p)
   for tn,tl in (("logit",lr()),):
    for gb in ("auto",.1):
      for od in ((1.,(1,1,1)),(1.,(1,1,4)),(1,(1,4,2))):
        compare(f"sat={sys.argv[1]} n={n} policy,tilt,tilt {tn} g={gb} {od}",d,DynamicRegimen("q",(q1,Incremental(od[0]),F(*od[1]))),tl,nc,g_bounds=gb,**A)
