"""The chance that the whole study passes at 2,400 fits a cell, on cleverly-tmle 3447345d. A withheld estimate is in no leg. Pilot samples are resampled twice: once for the pilot's own error, once for the study. The ceiling: the mean standard error over the SD is under 2 at the 99% upper end."""
import os,sys; os.environ.update(OMP_NUM_THREADS="1"); from laws7 import *; from scipy.stats import beta
rng=np.random.default_rng(8); N,B=2400,1000
lo=lambda k,n:beta.ppf(.005,k,n-k+1) if k>0 else 0.; up=lambda k,n:beta.ppf(.995,k+1,n-k) if k<n else 1.
total=1.; cells=dict(primary=(3,"p"),light=(3,""),rare=(3,"gcw"),rare_mid=(3,"gcw"),rare_high=(3,"gw"),rare_low=(3,""),rare_zero=(3,""),unequal=(1,"gcw"),swapped=(1,"gcw"),static_late=(2,"gcw"))
for c,(t,legs) in cells.items():
    D=pd.read_pickle(f"pil_{c}.pkl"); D=D[D.err.isna()] if "err" in D else D; D=D[D.t==t]; wd=(D.label=="withheld"); S=read(D); shown=S.set_index("seed")
    X=np.column_stack([S.flag,S.c_old,S.c_new,S.e,S.se_new,S.se_old,np.sqrt(S.V+100*S.new)/(S.psi*(1-S.psi))]).astype(float); X=np.vstack([X,np.full((wd.sum(),7),np.nan)]); n=len(X); res=[]; mut=0
    for b in range(B):
        Y=X[rng.integers(n,size=n)][rng.integers(n,size=N)]; Y=Y[~np.isnan(Y[:,0])]; fl,o,w,e,s,s0,sx=Y.T; m=fl>0 if legs!="p" else np.ones(len(Y),bool); k=m.sum(); r={"floor":lo(w[m].sum(),k)>=.9}; sd=e.std(); u=1+2.576/np.sqrt(2*len(Y))
        if "g" in legs: a=((w>o)&m).sum(); d=((w!=o)&m).sum(); r["gain"]=d>0 and lo(a,d)>.5
        if "c" in legs: r["today control"]=up(o[m].sum(),k)<.9
        if "w" in legs: r["ceiling"]=s.mean()/sd*u<2; mut+=sx.mean()/sd*u<2
        if legs=="p": r["bias"]=abs(e.mean())+2.576*sd/np.sqrt(len(Y))<.25*sd; r["SE ratio"]=.8<s.mean()/sd*(2-u) and s.mean()/sd*u<1.2
        res.append(r)
    R=pd.DataFrame(res); j=R.all(axis=1).mean(); total*=j; f=S.flag.astype(bool); q=S.shift(0) if False else S["shift"]>0
    print(f"{c:11s} t={t} withheld {wd.mean():.3f} supported {(D.label=='supported').mean():.3f} flagged {f.sum()} today {S[f].c_old.mean():.3f} rule {S[f].c_new.mean():.3f} rest {S[~f].c_new.mean():.3f} all {S.c_old.mean():.3f} {S.c_new.mean():.3f} SE/SD {S.se_old.mean()/S.e.std():.2f} {S.se_new.mean()/S.e.std():.2f} bias/SD {S.e.mean()/S.e.std():.2f} | shown with an unseen share: {q.sum()} today {S[q].c_old.mean():.3f} rule {S[q].c_new.mean():.3f}"); print("   ",R.mean().round(3).to_dict(),"all",round(j,3),"| ten times the added SE passes the ceiling:",mut/B)
print("whole study",round(total,3))
