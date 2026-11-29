# Review 4 checks of the rev-4 kinked DL-point law (independent of kink.py's quadrature where stated).
#  A: truths (ATE, efficient variance) by a 400+400 split / 400 Gauss-Legendre rule, an unsplit
#     64-point rule (what a design test that forgets the split would compute), and 4e7 MC draws;
#  B: FLEX population limit error per arm and rung at 128+128 split / 128 points, and unsplit 64,
#     to test that the rate check's verdict does not hinge on quadrature;
#  C: the same rate check on DL-mar (fit weight g_a * P(C=1|a,W)), in both the fit norm
#     E[1(A=a)C (.)^2] and the arm norm E[1(A=a)(.)^2];
#  D: the outcome-limit statistic and the rev-2 witness at the pilot size (R draws, 0.9 n training
#     fold) at n = 1,000 and 2,000, on DL-point and DL-mar (composed representer 1(A=a)C/(g_a pi_a)).
# usage: check.py R   (R = 200 is the pilot size)
import sys
src=open('/home/user/cleverly-beta-plans/rows/R1/proto/rev4/kink.py').read().split('CANDS=')[0]
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(src)
R=int(sys.argv[1]) if len(sys.argv)>1 else 200
f=lambda w1,w2: 1.6*np.maximum(0,w1-0.2)
pic=lambda a,w2: ex(1.2-0.6*a+0.5*w2)
def gridn(n1,n2,split):
    xa,wa=leggauss(n1)
    if split is None: x1,w1=xa,wa
    else:
        lo=(xa+1)/2*(split+1)-1; hi=(xa+1)/2*(1-split)+split
        x1,w1=np.r_[lo,hi],np.r_[wa*(split+1)/2,wa*(1-split)/2]
    x2,w2=leggauss(n2); a,b=np.meshgrid(x1,x2,indexing='ij')
    return (np.tile(a.ravel(),2),np.tile(b.ravel(),2),np.repeat([0.,1.],a.size),np.tile(np.outer(w1,w2).ravel()/4,2)*0.5)
def useg(G):
    global W1,W2,W3,pw,u1,u2,Wq
    W1,W2,W3,pw=G; u1=(W1+1)/2; u2=(W2+1)/2; Wq=np.column_stack([W1,W2,W3])
def truths(mar=False):
    g1=ex(lg()); Q={a:ex(lq(a)+f(W1,W2)) for a in (1,0)}; ate=np.sum(pw*(Q[1]-Q[0]))
    p1=pic(1,W2) if mar else 1; p0=pic(0,W2) if mar else 1
    V=np.sum(pw*((Q[1]-Q[0]-ate)**2+Q[1]*(1-Q[1])/(g1*p1)+Q[0]*(1-Q[0])/((1-g1)*p0))); return ate,V
print("A: truths")
for lab,G in (("split 400+400 x 400",gridn(400,400,0.2)),("split 32+32 x 64 (kink.py)",gridn(32,64,0.2)),("unsplit 64 x 64",gridn(64,64,None))):
    useg(G); a,V=truths(); a2,V2=truths(True); print(f"  {lab}: DL-point ATE {a:.6f} V {V:.5f}; DL-mar V {V2:.5f}")
rng=np.random.default_rng(7); s=0; s2=0; N=0
for _ in range(40):
    m=10**6; w1=rng.uniform(-1,1,m); w2=rng.uniform(-1,1,m); w3=rng.binomial(1,.5,m); W=np.column_stack([w1,w2,w3])
    d=ex(qlin(W,np.ones(m),"DL")+f(w1,w2))-ex(qlin(W,np.zeros(m),"DL")+f(w1,w2)); s+=d.sum(); s2+=(d**2).sum(); N+=m
mu=s/N; print(f"  MC 4e7: ATE {mu:.5f} (MC SE {np.sqrt(s2/N-mu**2)/np.sqrt(N):.5f})")
def limits(k,m,mar=False,lam=None):
    g1=ex(lg()); PA={1:g1,0:1-g1}; D=popdense(k); out={}
    for a in (1,0):
        q0=ex(lq(a)+f(W1,W2)); wfit=pw*PA[a]*(pic(a,W2) if mar else 1)
        qb=ex(D@ridge_logit(D,q0,wfit,1e-3/m if lam is None else lam))
        out[a]=(np.sqrt(np.sum(wfit*(qb-q0)**2)),np.sqrt(np.sum(pw*PA[a]*(qb-q0)**2)),qb)
    return out
print("B/C: FLEX limit error (treated/control) at k = 0,1,2 (m = 900, 1800, 3600)")
for lab,G in (("split 32+32 x 64",gridn(32,64,0.2)),("split 128+128 x 128",gridn(128,128,0.2)),("unsplit 64 x 64",gridn(64,64,None))):
    useg(G)
    for mar in (False,True):
        L=[limits(k,m,mar) for m,k in ((900,0),(1800,1),(3600,2))]
        fit=" ".join(f"{l[1][0]:.5f}/{l[0][0]:.5f}" for l in L); arm=" ".join(f"{l[1][1]:.5f}/{l[0][1]:.5f}" for l in L)
        ok=lambda j: all(L[i][1][j]>L[i+1][1][j]>0 and L[i][0][j]>L[i+1][0][j] for i in (0,1))
        print(f"  {lab} {'DL-mar' if mar else 'DL-point'}: fit norm {fit}; arm norm {arm}; strictly falling fit/arm: {ok(0)}/{ok(1)}")
print("D: outcome-limit statistic at the pilot size, SD units; rev-2 penalty witness")
useg(gridn(32,64,0.2)); g1=ex(lg()); PA={1:g1,0:1-g1}
for mar in (False,True):
    ate,V=truths(mar); rng=np.random.default_rng(4040+mar)
    for n in (1000,2000):
        m=int(0.9*n); k=flex_k(m); J=max(4,int(m**0.2)); sd=np.sqrt(V/n)
        Lb=limits(k,m,mar); L2=limits(k,m,mar,lam=1e-3)
        pa={a:PA[a]*(pic(a,W2) if mar else 1) for a in (1,0)}
        st=[]; st2=[]; nerr=[]
        for r in range(R):
            W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)]); A=rng.binomial(1,gfun(W,"DL"))
            C=rng.binomial(1,pic(A,W[:,1])) if mar else np.ones(m,int)
            Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); t=0; t2=0; e=0
            for a in (1,0):
                sg=1 if a==1 else -1; q0=ex(lq(a)+f(W1,W2))
                sel,fits=cv_fit(Bs*((A==a)&(C==1))[:,None],Bs,rng); d=Bq@fits[sel]-1/pa[a]
                t+=sg*np.sum(pw*pa[a]*d*(q0-Lb[a][2])); t2+=sg*np.sum(pw*pa[a]*d*(q0-L2[a][2]))
                e=max(e,np.sqrt(np.sum(pw*pa[a]*d**2)))
            st.append(t/sd); st2.append(t2/sd); nerr.append(e)
        st=np.array(st); st2=np.array(st2)
        print(f"  {'DL-mar' if mar else 'DL-point'} n={n} k={k}: V {V:.3f}; statistic {st.mean():+.4f} (MC SE {st.std()/np.sqrt(R):.4f}, max |draw| {np.abs(st).max():.4f}); "
              f"rev-2 witness {st2.mean():+.4f} (MC SE {st2.std()/np.sqrt(R):.4f}; P(mean > 0.10) by normal approx {1-norm.cdf((0.10-st2.mean())/(st2.std()/np.sqrt(R))):.3f}); "
              f"max-arm ||ahat-a0|| mean {np.mean(nerr):.3f}, max {np.max(nerr):.3f}")
