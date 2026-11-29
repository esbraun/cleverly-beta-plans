# Rev 5 (review-4 M-1, N2): the bounded rate check of FLEX's population limit on kinked DL-point
# (arm norm E[1(A=a)(.)^2]) and DL-mar (fit norm E[1(A=a) C (.)^2]), for the declared learner and
# the mutation witnesses: part 1 ||Qbar - Q0|| <= 0.01 at every rung; part 2 error at rung 3 <= 0.6 x
# error at rung 1; per arm. Quadrature split at the kink (kink.py). About 30 s.
import sys
src=open('/home/user/cleverly-beta-plans/rows/R1/proto/rev4/kink.py').read().split('CANDS=')[0]
sys.argv=sys.argv[:1]; exec(src)
f=lambda w1,w2: 1.6*np.maximum(0,w1-0.2)
setgrid(0.2,None); g1=ex(lg()); PA={1:g1,0:1-g1}; Q0={a:ex(lq(a)+f(W1,W2)) for a in (1,0)}
def T(k): return np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1)
MUT={"declared":lambda k,m:(popdense(k),1e-3/m), "knots frozen k=0":lambda k,m:(popdense(0),1e-3/m),
     "knots frozen k=1":lambda k,m:(popdense(1),1e-3/m), "W3 dropped":lambda k,m:(T(k),1e-3/m),
     "total penalty x100":lambda k,m:(popdense(k),1e-1/m), "rev-2 penalty (1e-3 per obs)":lambda k,m:(popdense(k),1e-3)}
RUNGS=((900,0),(1800,1),(3600,2))
for law in ("DL-point","DL-mar"):
    pi={a:(ex(1.2-0.6*a+0.5*W2) if law=="DL-mar" else np.ones_like(W1)) for a in (1,0)}
    for name,mk in MUT.items():
        e=[]
        for m,k in RUNGS:
            D,lam=mk(k,m); w={a:pw*PA[a]*pi[a] for a in (1,0)}
            e.append([np.sqrt(np.sum(w[a]*(ex(D@ridge_logit(D,Q0[a],w[a],lam))-Q0[a])**2)) for a in (1,0)])
        e=np.array(e); p1=bool(np.all(e<=0.01)); r=e[2]/e[0]; p2=bool(np.all(r<=0.6))
        print(f"{law:8s} {name:30s} "+" ".join(f"{x[0]:.4f}/{x[1]:.4f}" for x in e)+
              f" | max {e.max():.4f} part1 {'pass' if p1 else 'FAIL'} | ratio {r[0]:.2f}/{r[1]:.2f} part2 {'pass' if p2 else 'FAIL'}")
