# Direct-TMLE remainder E[(alpha-alpha0)(Q0-Qbar)] when Qbar is the population limit of the declared
# ridge FLEX, on DL-point and NA: alpha = cosine-tensor projection (J(n)), and alpha = default
# scalar learner fit (c1 = 1/2, 15 draws). In SD units at n.
import os, numpy as np
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('scalarpen.py').read().split("for n in (1000,4000):")[0])
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/review2/flexridge.py').read().split("for law in")[0].split("exec(open('dense.py')")[1].split("\n",1)[1])
def dense_f(k):
    B1=bs_q(u1,k,False);B2=bs_q(u2,k,False); T=np.einsum('ni,nj->nij',B1,B2).reshape(len(u1),-1)
    return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
def gfun(W,law):
    w1,w2,w3=W[:,0],W[:,1],W[:,2]
    return ex(0.3+0.9*w1-0.7*w2+0.8*w1*w2+0.3*w3+0.6*np.sin(np.pi*w1)) if law=="DL" else ex(0.2+0.5*w1-0.4*w2+1.6*w1*w2*(2*w3-1))
def cosq(J):
    T=np.einsum('ni,nj->nij',cosb(u1,J),cosb(u2,J)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
for law in ("DL","NA"):
    lg,lq=LAWS[law]; g1=ex(lg()); Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
    V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
    for n in (1000,4000):
        k=max(3,int(n**0.2)+1); D=dense_f(k); m=int(0.9*n); J=max(4,int(m**0.2))
        Qb={A:ridge(D,Q(A),pw*pa,0.5e-3) for A,pa in ((1,g1),(0,1-g1))}
        lim=0
        for A,pa in ((1,g1),(0,1-g1)):
            ab=proj(cosq(J),1/pa,pw*pa); t=np.sum(pw*pa*(ab-1/pa)*(Q(A)-Qb[A])); lim+= t if A==1 else -t
        fits=[]
        for r in range(15):
            W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)]); A_=rng.binomial(1,gfun(W,law))
            Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); b=0
            for arm,pa in ((1,g1),(0,1-g1)):
                ah=Bq@fit_scalar(Bs*(A_==arm)[:,None],Bs,0.5,ell(m)); t=np.sum(pw*pa*(ah-1/pa)*(Q(arm)-Qb[arm])); b+= t if arm==1 else -t
            fits.append(b)
        sd=np.sqrt(V/n)
        print(f"{law} n={n}: remainder with projection {lim/sd:+.3f} SD; with fitted alpha {np.mean(fits)/sd:+.3f} SD (mcse {np.std(fits)/np.sqrt(15)/sd:.3f})")
