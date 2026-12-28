"""M4: the chance that the whole study passes at 2,400 fits a cell. Pilot samples are resampled twice: once for the pilot's own error, once for the study."""
import os,sys; os.environ.update(OMP_NUM_THREADS="1"); from laws5 import *; from scipy.stats import beta
rng=np.random.default_rng(8); N,B=2400,2000
lo=lambda k,n:np.where(k>0,beta.ppf(.005,np.maximum(k,1),n-k+1),0.); up=lambda k,n:np.where(k<n,beta.ppf(.995,k+1,np.maximum(n-k,1)),1.)
total=1.; cells=dict(primary=(3,"p"),rare=(3,"gc"),rare_mid=(3,"gc"),rare_high=(3,"g"),rare_low=(3,""),rare_zero=(3,""),unequal=(1,"gc"),swapped=(1,"gc"),static_late=(2,"gc"))
for c,(t,legs) in cells.items():
    f=f"pil_{c}.pkl"
    if not os.path.exists(f): print("missing",c); continue
    D=pd.read_pickle(f); lost=1000-D.seed.nunique() if "err" not in D else 1000-D.seed.nunique(); D=read(D); D=D[D.t==t]; X=np.column_stack([D.flag,D.c_old,D.c_new,D.e,D.se_new]).astype(float); n=len(X); ok=np.ones(B,bool); part={}
    names=["floor"]+(["gain"] if "g" in legs else [])+(["today control"] if "c" in legs else [])+(["bias","SE ratio"] if legs=="p" else []); P_=np.zeros((B,len(names)),bool)
    for b in range(B):
        Y=X[rng.integers(n,size=n)][rng.integers(n,size=N)]; fl,o,w,e,s=Y.T; m=fl>0 if legs!="p" else np.ones(N,bool); k=m.sum(); r=[lo(w[m].sum(),k)>=.9]
        if "g" in legs: a=((w>o)&(m)).sum(); d=((w!=o)&m).sum(); r.append(d>0 and lo(a,d)>.5)
        if "c" in legs: r.append(up(o[m].sum(),k)<.9)
        if legs=="p": sd=e.std(); r+= [abs(e.mean())+2.576*sd/np.sqrt(N)<.25*sd, .8<s.mean()/sd*(1-2.576/np.sqrt(2*N)) and s.mean()/sd*(1+2.576/np.sqrt(2*N))<1.2]
        P_[b]=r
    j=P_.all(1).mean(); total*=j; print(f"{c:10s} flagged {X[:,0].mean():.3f} today {X[X[:,0]>0,1].mean():.3f} rule {X[X[:,0]>0,2].mean():.3f}",dict(zip(names,P_.mean(0).round(3))),"all",round(j,3),"| only an empty path",round(D.only_empty.mean(),3))
print("whole study",round(total,3))
