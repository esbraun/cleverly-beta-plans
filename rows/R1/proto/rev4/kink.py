# Rev 4 (review-3 M-1, m1): law DL-point with an outcome term outside FLEX's span at every finite k.
# Candidates: c * max(0, W1 - 0.2) (a kink at u = 0.6, off every knot of the rev-3 rule) and
# c * 1(W2 > 0.3) (a threshold). Quadrature is split at the kink / threshold (32 + 32
# Gauss-Legendre points), so the truth integrals are exact to quadrature precision.
#  part 1: FLEX population limit error ||Qbar - Q0|| per arm at k = 0..4 for each candidate;
#  part 2 (chosen law, R draws per rung, training fold 0.9 n): FLEX fitted, default representer
#    (CV) fitted on the same rows; ||Qhat - Q0||; ATE remainder E[g(alphahat - alpha0)(Q0 - Qhat)];
#    the design-test statistic E[g(alphahat - alpha0)(Q0 - Qbar)] with Qbar FLEX's population limit
#    (mean over draws), its Cauchy-Schwarz cap, and the same statistic for the rev-2 penalty
#    (1e-3 per observation) at the rev-3 knots (mutation witness); all in SD units at n;
#  part 3: C-fixed expected reading (fixed main-terms dictionary) with the declared FLEX on the law.
# usage: kink.py R
import sys
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
from numpy.polynomial.legendre import leggauss
R=int(sys.argv[1]) if len(sys.argv)>1 else 10
def grid(split1=None,split2=None):
    def axis(split):
        if split is None:
            x,w=leggauss(64); return x,w
        xa,wa=leggauss(32); lo=(xa+1)/2*(split+1)-1; hi=(xa+1)/2*(1-split)+split
        return np.r_[lo,hi], np.r_[wa*(split+1)/2, wa*(1-split)/2]
    x1,w1=axis(split1); x2,w2=axis(split2); a,b=np.meshgrid(x1,x2,indexing='ij')
    G1=np.tile(a.ravel(),2); G2=np.tile(b.ravel(),2); G3=np.repeat([0.,1.],a.size); gw=np.tile(np.outer(w1,w2).ravel()/4,2)*0.5
    return G1,G2,G3,gw
def setgrid(s1,s2):
    global W1,W2,W3,pw,u1,u2,Wq
    W1,W2,W3,pw=grid(s1,s2); u1=(W1+1)/2; u2=(W2+1)/2; Wq=np.column_stack([W1,W2,W3])
def popdense(k):
    T=np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
lg,lq=LAWS["DL"]
CANDS={"kink 0.8 max(0,W1-0.2)":(0.2,None,lambda w1,w2: 0.8*np.maximum(0,w1-0.2)),
       "kink 1.6 max(0,W1-0.2)":(0.2,None,lambda w1,w2: 1.6*np.maximum(0,w1-0.2)),
       "threshold 0.6 1(W2>0.3)":(None,0.3,lambda w1,w2: 0.6*(w2>0.3))}
print("part 1: FLEX limit error per arm (arm1/arm0) at k interior knots, penalty 1e-3/m")
for name,(s1,s2,f) in CANDS.items():
    setgrid(s1,s2); g1=ex(lg()); PA={1:g1,0:1-g1}; Q0={a:ex(lq(a)+f(W1,W2)) for a in (1,0)}; out=[]
    for m,k in ((900,0),(1800,1),(3600,2),(7776,3),(16807,4)):
        D=popdense(k); e=[np.sqrt(np.sum(pw*PA[a]*(ex(D@ridge_logit(D,Q0[a],pw*PA[a],1e-3/m))-Q0[a])**2)) for a in (1,0)]
        out.append(f"k={k} {e[0]:.4f}/{e[1]:.4f}")
    print(f"  {name}: "+"; ".join(out))
CH="kink 1.6 max(0,W1-0.2)"; s1,s2,f=CANDS[CH]; setgrid(s1,s2)
g1=ex(lg()); PA={1:g1,0:1-g1}; Q0={a:ex(lq(a)+f(W1,W2)) for a in (1,0)}
ate=np.sum(pw*(Q0[1]-Q0[0])); V=np.sum(pw*((Q0[1]-Q0[0]-ate)**2+Q0[1]*(1-Q0[1])/g1+Q0[0]*(1-Q0[0])/(1-g1)))
print(f"part 2: law DL-point + {CH}: ATE {ate:.4f}, efficient variance {V:.3f}")
rng=np.random.default_rng(404)
for n in (1000,2000,4000):
    m=int(0.9*n); k=flex_k(m); J=max(4,int(m**0.2)); D=popdense(k); sd=np.sqrt(V/n)
    Qb={a:ex(D@ridge_logit(D,Q0[a],pw*PA[a],1e-3/m)) for a in (1,0)}
    Qr2={a:ex(D@ridge_logit(D,Q0[a],pw*PA[a],1e-3)) for a in (1,0)}
    le={a:np.sqrt(np.sum(pw*PA[a]*(Qb[a]-Q0[a])**2)) for a in (1,0)}
    le2={a:np.sqrt(np.sum(pw*PA[a]*(Qr2[a]-Q0[a])**2)) for a in (1,0)}
    qerr={1:[],0:[]}; rem=[]; stat=[]; cap=[]; statr2=[]
    for r in range(R):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)]); A=rng.binomial(1,gfun(W,"DL"))
        Y=rng.binomial(1,ex(qlin(W,A,"DL")+f(W[:,0],W[:,1]))).astype(float)
        Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); Fq=flex_basis(Wq,W,k); t=0; s_=0; c_=0; s2=0
        for a in (1,0):
            sg=1 if a==1 else -1
            Qh=ex(Fq@ridge_logit(flex_basis(W[A==a],W,k),Y[A==a])); qerr[a].append(np.sqrt(np.sum(pw*PA[a]*(Qh-Q0[a])**2)))
            sel,fits=cv_fit(Bs*(A==a)[:,None],Bs,rng); d=Bq@fits[sel]-1/PA[a]
            t+=sg*np.sum(pw*PA[a]*d*(Q0[a]-Qh)); s_+=sg*np.sum(pw*PA[a]*d*(Q0[a]-Qb[a])); s2+=sg*np.sum(pw*PA[a]*d*(Q0[a]-Qr2[a]))
            c_+=np.sqrt(np.sum(pw*PA[a]*d**2))*le[a]
        rem.append(t/sd); stat.append(s_/sd); cap.append(c_/sd); statr2.append(s2/sd)
    mc=lambda v: f"{np.mean(v):+.4f} (MC SE {np.std(v)/np.sqrt(R):.4f})"
    print(f"  n={n} k={k}: limit error {le[1]:.4f}/{le[0]:.4f}; ||Qhat-Q0|| {np.mean(qerr[1]):.4f}/{np.mean(qerr[0]):.4f}; "
          f"remainder with Qhat {mc(rem)} SD; design statistic with Qbar {mc(stat)} SD, CS cap {np.mean(cap):.4f} SD; "
          f"rev-2 penalty: limit error {le2[1]:.4f}/{le2[0]:.4f}, statistic {mc(statr2)} SD")
print("part 3: C-fixed (fixed main-terms dictionary) with the declared FLEX on the law")
main=np.column_stack([np.ones_like(u1),u1,u2,W3])
for n in (1000,2000,4000):
    m=int(0.9*n); k=flex_k(m); D=popdense(k); p=D.shape[1]; phis={}; bias=0
    for a in (1,0):
        w=pw*PA[a]; qa=Q0[a]; abar=proj(main,1/PA[a],w); Qbar=ex(D@ridge_logit(D,qa,w,1e-3/m))
        bias+=(1 if a==1 else -1)*np.sum(w*(abar-1/PA[a])*(qa-Qbar))
        I=(D*(w*Qbar*(1-Qbar))[:,None]).T@D; c=(D*(w*(abar-1/PA[a])*Qbar*(1-Qbar))[:,None]).sum(0)
        phis[a]=D@np.linalg.solve(I+1e-12*np.eye(p),c)
    vD=0; vT=0
    for a in (1,0):
        qa=Q0[a]; sg=1 if a==1 else -1
        for y,py in ((1,qa),(0,1-qa)):
            pr=pw*PA[a]*py; Dv=(Q0[1]-Q0[0]-ate)+sg*(y-qa)/PA[a]; vD+=np.sum(pr*Dv**2); vT+=np.sum(pr*(Dv+sg*phis[a]*(y-qa))**2)
    print(f"  n={n} k={k}: limit ATE bias {bias/np.sqrt(vD/n):+.4f} SD; SE ratio {np.sqrt(vD/vT):.3f}")
