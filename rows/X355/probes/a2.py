from base import *
# units censored at visit 2 after taking the level that no follower has; three levels, random data, folds; opposite signs; covariate-varying error
F=lambda *x:Incremental({i:float(v) for i,v in enumerate(x)})
P=lambda t2,t1=Incremental(1.):DynamicRegimen("q",(t1,t2))
def cens(seed,n=2000,all_=True):
    g=np.random.default_rng(seed); w=np.arange(n)%2; a=(g.random(n)<.5).astype(int); b=(g.random(n)<np.where(a==0,.3,.5)).astype(int)
    c2=np.where((a==0)&(b==1),0,(g.random(n)<.9).astype(int)); y=np.where(c2==1,(g.random(n)<.3)*1.,np.nan)
    return pd.DataFrame(dict(W=w,A1=a,C1=1,A2=b,C2=c2,Y=y))
class K(LogisticRegression): pass
for tn,tl in (("constant",DummyClassifier()),("logistic",lr())):
  for od in (.5,1.,3.):
    d=cens(1)
    try: show(f"level taken but all censored, {tn}, odds {od}",moves(d,P(Incremental(od)),[(0,1)],tl=tl,censoring=["C1","C2"]))
    except Exception as x: print(tn,od,type(x).__name__,str(x)[:300])
def law3(seed,n=1500,miss=((0,2),)):
    g=np.random.default_rng(seed); w=g.integers(0,3,n); a=(g.random(n)<.3+.2*w).astype(int); 
    s=np.c_[np.zeros(n),-.5+.8*w*a-.6*w*(1-a),.4*w-.3]; pr=np.exp(s)
    for h,l in miss: pr[a==h,l]=0
    pr/=pr.sum(1,keepdims=True); b=(g.random(n)[:,None]>pr.cumsum(1)).sum(1); return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=(g.random(n)<.2+.1*w).astype(int)))
class Ln(LogisticRegression): pass
for nm,miss in (("one empty",((0,2),)),("two empty",((0,1),(0,2))),("one in each",((0,2),(1,1)))):
  for tn,tl in (("constant",DummyClassifier()),("logistic",lr())):
    for f,nf in ((F(1,4,.5),1),(F(1,.3,5),1),(F(1,4,.5),5)):
      try: show(f"3 levels {nm} {tn} {list(f.odds_ratio.values()) if hasattr(f,'odds_ratio') and isinstance(f.odds_ratio,dict) else ''} folds {nf}",moves(law3(5,miss=miss),P(f,Incremental(2.)),list(miss),tl=tl,n_folds=nf))
      except Exception as x: print(nm,tn,nf,type(x).__name__,str(x)[:200])
# error of another sign in each covariate group: not covered by one error per history and level
d=law3(5); pl=P(F(1,4,.5),Incremental(2.))
for tn,tl in (("constant",DummyClassifier()),("logistic",lr())):
    e0=run(d,pl,tl=tl)[2].psi; m=[(run(d,pl,e=[(0,2,.02,0)],w=w,tl=tl)[2].psi-e0)/.02 for w in (0,1,2)]
    print("error in one covariate group at a time,",tn,np.round(m,5),"sum of absolute values",np.abs(m).sum().round(5),"common",round(abs(sum(m)),5))
