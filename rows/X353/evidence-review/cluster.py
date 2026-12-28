"""B1 through whole fits: treated arm of 25 sites of 20 and 475 single patients; at visit 2 a large site fails together (chance d) or not at all (icc 1), or by a beta mixture. cluster.py R icc d"""
import sys; A=sys.argv; sys.argv=['x']; from laws5 import *
def one(seed,icc,d,which):
    P.CLUSTER=which; rng=np.random.default_rng([seed,4]); big,small=25,475; idt=np.r_[np.repeat(np.arange(big),20),big+np.arange(small)]; n1=len(idt); n=2*n1; g=np.r_[idt,1000+np.arange(n1)]; a=np.r_[np.ones(n1,int),np.zeros(n1,int)]
    y1=rng.random(n)<.1; ps=(rng.random(big)<d).astype(float) if icc==1 else rng.beta(d*(1/icc-1),(1-d)*(1/icc-1),big); h=np.zeros(n); h[:20*big]=np.repeat(ps,20); h[n1:]=.1; y2=rng.random(n)<h
    f=pd.DataFrame(dict(W=rng.normal(size=n),A=a,Y1=y1*1.,Y2=np.where(y1,np.nan,y2),site=g))
    for x in (P.INFO,P.CELL,P.STATE,P.RAW,P.RAWINV,P.KEEP): x.clear()
    r=LTMLE({"treated":1,"never":0},reference="never",n_folds=1,simultaneous=False,survival_model="hazard",targeting="iterative",random_state=0,outcome_learner=LR(),treatment_learner=LR()).fit(f,treatment="A",outcome=["Y1","Y2"],baseline=["W"],id="site")
    e=r.estimates["risk_regimen[treated @ t=2]"]; new=0. if e.node is None else e.node.node_variance; old=0. if e.node is None else P.SHIPPED.bound(e.node.gradient); T=.1+.9*500*d/n1; s=e.psi*(1-e.psi); z=abs(L(e.psi)-L(T))*s
    return dict(cut=which,flag=e.node is not None,old=z<=1.96*np.sqrt(e.std_error**2-new+old),new=z<=1.96*e.std_error,se=e.std_error,seold=np.sqrt(e.std_error**2-new+old),label=e.support.label)
R,icc,d=int(A[1]),float(A[2]),float(A[3]); D=pd.DataFrame(Parallel(4)(delayed(one)(s,icc,d,w) for s in range(R) for w in (False,True)))
print("icc",icc,"d",d,D.label.unique()); print(D.groupby(["cut","flag"])[["old","new","seold","se"]].mean().round(3).join(D.groupby(["cut","flag"]).size().rename("n")).to_string()); print(D.groupby("cut")[["old","new"]].mean().round(3).to_string())
