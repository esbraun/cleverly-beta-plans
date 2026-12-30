"""Exact coverage of the ratio of two two-node policies in the law of `independent-plan-review-repeat.md`, section 2, with the follower counts fixed.
1,000 people. Shared stratum, 500: m follow the level that both policies take at node 2. Deciding stratum, 500: k follow level 1 and k follow level 0.
Both policies treat at node 1 and part at node 2 in the deciding stratum. Empirical mechanism, saturated risks. All outcome counts are enumerated.
wald = today; none = skew-widened t; always = added variance on every fit; flag = X334's flag (rev 9). lower = the flag rule, with the reach of a
shared group that shows one value replaced by the move of the log ratio when its risk goes to the binomial limit. The curve holds the baseline part."""
import numpy as np
from scipy import stats
Z=stats.norm.ppf(.975);C=2*Z*Z+1
def run(x,y,w,m=3,k=100,n=1000,q0=None):
    a=n/2;i,j,l=(g.ravel().astype(float) for g in np.meshgrid(np.arange(m+1),np.arange(k+1),np.arange(k+1),indexing="ij"));P=stats.binom.pmf(i,m,x)*stats.binom.pmf(j,k,y)*stats.binom.pmf(l,k,w)
    X,Y,W=i/m,j/k,l/k;p1,p0=(X+Y)/2,(X+W)/2;ok=(p1>0)&(p1<1)&(p0>0)&(p0<1);e=np.where(ok,np.log(np.where(ok,p1,1)/np.where(ok,p0,1)),0)-np.log((x+y)/(x+w));b1,b0=1/np.where(ok,p1,1),-1/np.where(ok,p0,1)
    base=[b1*(X-p1)+b0*(X-p0),b1*(Y-p1)+b0*(W-p0)]  # baseline part, shared and deciding stratum
    G=[(m,X,(b1+b0)*a/m,base[0],i),(k,Y,b1*a/k,base[1],j),(k,W,b0*a/k,base[1],l)];S={}
    for q in(2,3,4):
        s=(a-m)*base[0]**q+(a-2*k)*base[1]**q
        for N,r,h,b,E in G: s=s+E*(h*(1-r)+b)**q+(N-E)*(-h*r+b)**q
        S[q]=s
    v=S[2]/n**2;x2=np.where(S[2]>1e-20,S[2],1.);acc=S[3]/(6*x2**1.5);t=stats.t.ppf(.975,np.maximum(2/np.maximum(S[4]/x2**2-1/n,1e-12),5));T=0*v;T2=0*v
    for g,(N,r,h,b,E) in enumerate(G):
        lim=1-.025**(1/N);one=(E==0)|(E==N);mass=abs(h)*N/n;R=np.where(one,lim*mass,0.);V=(E*(h*(1-r))**2+(N-E)*(h*r)**2)/n**2;T+=np.maximum(0,(R/Z)**2-V)
        if g==0:
            X2=np.where(E==0,lim,1-lim);R=np.where(one,abs(np.log((X2+Y)/(X2+W)*p0/np.where(ok,p1,1))) if False else abs(np.log(np.where(ok,(X2+Y)/(X2+W),1))-np.log(np.where(ok,p1,1)/np.where(ok,p0,1))),0.)
        T2+=np.maximum(0,(R/Z)**2-V)
    t=np.where(np.isfinite(t),t,Z);acc=np.where(np.isfinite(acc),acc,0);out={}
    def hit(s,skew=True): lo,hi=(np.maximum(t,t-acc*C),np.maximum(t,t+acc*C)) if skew else (Z,Z);return (e-s*lo<=1e-12)&(e+s*hi>=-1e-12)&ok,(s*lo+s*hi)/2
    sd=np.sqrt(v);fl=lambda T:np.where(np.sqrt(1+T/np.maximum(v,1e-300))>1.3,T,0);L0=(P*hit(sd,False)[1])[ok].sum()
    for nm,(h,l) in dict(wald=hit(sd,False),none=hit(sd),always=hit(np.sqrt(v+T)),flag=hit(np.sqrt(v+fl(T))),lower=hit(np.sqrt(v+fl(T2)))).items(): out[nm]=((P*h)[ok].sum()/P[ok].sum(),(P*l)[ok].sum()/L0)
    F=fl(T)>0;out["flagged"]=((P*F)[ok].sum()/P[ok].sum(),0);out["kept"]=(P[ok].sum(),0);return out
if __name__=="__main__":
    for law in((.5,.1,.8),(.45,.05,.8),(.5,.4,.6)): print(law," | ".join("%s %.5f"%(k,a)+(" (%.2f)"%b if b else "") for k,(a,b) in run(*law).items()))
    # how the shortfall depends on the number of shared followers, and the largest cost of the flag on a grid
    for m in(1,2,3,5,8,12,20): print("shared followers",m," | ".join("%s %.3f"%(k,a) for k,(a,b) in run(.5,.1,.8,m).items()))
    B=[]
    for m in(1,2,3,5,8,12,20):
        for k in(30,100):
            for x in(.05,.2,.5,.8,.95):
                for y in(.05,.2,.4,.6,.9):
                    for w in(.05,.2,.4,.6,.9):
                        if y!=w: r=run(x,y,w,m,k);B.append((m,k,x,y,w,*[r[c][0] for c in("wald","none","always","flag","lower","kept")]))
    B=np.array(B);B=B[B[:,-1]>.8];d=B[:,7]-B[:,8]
    print(len(B),"laws of a grid | under .93: "+", ".join("%s %d (lowest %.3f)"%(c,(B[:,5+i]<.93).sum(),B[:,5+i].min()) for i,c in enumerate(("wald","none","always","flag","lower"))))
    print("cost of the flag: over .004 at %d laws, over .01 at %d, largest %.4f"%((d>.004).sum(),(d>.01).sum(),d.max()));print("largest:",np.round(B[np.argsort(-d)[:4]],3).tolist())
    for m in(1,2,3,5,8,12,20): b=B[B[:,0]==m];print("   m",m,len(b),"laws, flag under .93: %d, lowest %.3f; today %d, %.3f; lower %d, %.3f"%((b[:,8]<.93).sum(),b[:,8].min(),(b[:,5]<.93).sum(),b[:,5].min(),(b[:,9]<.93).sum(),b[:,9].min()))
