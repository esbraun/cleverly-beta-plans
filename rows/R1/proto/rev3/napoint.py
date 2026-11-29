# Rev-3 default learner (tensor cosine J(n), scalar penalty, c1 by 5-fold inner CV over
# {5/4, 1, 3/4, 1/2, 3/8, 1/4}) on law NA or DL, n = 1000, 2000, 4000 (training fold 0.9 n), R draws:
#  - relative L2 error per arm for every fixed grid value and for the CV-selected c1; selection
#    frequencies; least-squares slope of log mean error against log n (M-2, B-1 item 4);
#  - the rev-1 additive dictionary with the same tuning: its error and its exact per-draw floor (the
#    projection of alpha0 onto that draw's own span, same quadrature norm), and min(error - floor)
#    (B-1 items 1-3);
#  - NA only: D-Qwrong and C-additive remainders E[g_a (alpha_hat - alpha0)(Q0 - Qbar)] per estimand
#    against the main-terms limit Qbar, with 99% bounds at R = 3,200 and the paired separation
#    threshold 0.5 min(C-additive 99% LB, exact limit) (M-1).
# usage: napoint.py LAW R
import sys
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
law=sys.argv[1]; R=int(sys.argv[2]); rng=np.random.default_rng(2026)
g1=ex(LAWS[law][0]()); PA={1:g1,0:1-g1}; Q0={a:ex(LAWS[law][1](a)) for a in (1,0)}
if law=="NA":
    Qb=main_terms_limit(law); Vs=variances(law)
    lim={}
    for a in (1,0):
        ab=proj(additive(8),1/PA[a],pw*PA[a]); lim[a]=np.sum(pw*PA[a]*(ab-1/PA[a])*(Q0[a]-Qb[a]))
    LIM={'ey1':lim[1],'ey0':lim[0],'ate':lim[1]-lim[0]}
    print("C-additive exact limit raw bias: "+", ".join(f"{k} {v:+.5f}" for k,v in LIM.items()))
NS=(1000,2000,4000); E={}; SEL={}; REM={}; GAP={}; FLOOR={}
for n in NS:
    m=int(0.9*n); J=max(4,int(m**0.2))
    for r in range(R):
        W,A,_=sample(m,law,rng)
        for d,mk in (("cos",lambda X: cos_dense(X,W,J)),("add",lambda X: add_dict(X,W))):
            Bs=mk(W); Bq=mk(Wq); t={}
            for a in (1,0):
                sel,f=cv_fit(Bs*(A==a)[:,None],Bs,rng)
                SEL.setdefault((d,a,n),[]).append(sel)
                for c,rho in f.items(): E.setdefault((d,a,n,c),[]).append(relerr(Bq@rho,PA[a]))
                ah=Bq@f[sel]; e=relerr(ah,PA[a]); E.setdefault((d,a,n,'cv'),[]).append(e)
                if d=="add":
                    fl=relerr(proj(Bq,1/PA[a],pw*PA[a]),PA[a]); FLOOR.setdefault((a,n),[]).append(fl); GAP.setdefault((a,n),[]).append(e-fl)
                if law=="NA": t[a]=np.sum(pw*PA[a]*(ah-1/PA[a])*(Q0[a]-Qb[a]))
            if law=="NA":
                for k,v in (('ey1',t[1]),('ey0',t[0]),('ate',t[1]-t[0])): REM.setdefault((d,k,n),[]).append(v)
mu=lambda v: float(np.mean(v)); se=lambda v: float(np.std(v)/np.sqrt(len(v)))
for d in ("cos","add"):
    for a in (1,0):
        for n in NS:
            row=" ".join(f"{c:g}:{mu(E[(d,a,n,c)]):.3f}" for c in GRID)
            fr=" ".join(f"{c:g}:{SEL[(d,a,n)].count(c)}" for c in GRID)
            print(f"{law} {d} arm{a} n={n} fixed[{row}] CV {mu(E[(d,a,n,'cv')]):.3f}±{se(E[(d,a,n,'cv')]):.3f} sd {np.std(E[(d,a,n,'cv')]):.3f} | selected {fr}")
        m_=[mu(E[(d,a,n,'cv')]) for n in NS]; print(f"{law} {d} arm{a} CV slope of log mean error = {np.polyfit(np.log(NS),np.log(m_),1)[0]:+.3f}")
for a in (1,0):
    for n in NS: print(f"{law} additive arm{a} n={n}: per-draw floor mean {mu(FLOOR[(a,n)]):.3f} min {min(FLOOR[(a,n)]):.3f}; min(error - floor) {min(GAP[(a,n)]):+.4f}")
if law=="NA":
    for n in NS:
        out=[]
        for k in ('ey1','ey0','ate'):
            hw=2.576*np.sqrt(Vs[k]/n/3200); dq=REM[("cos",k,n)]; ca=REM[("add",k,n)]
            ub=abs(mu(dq))+hw; lb=abs(mu(ca))-hw; thr=0.5*min(lb,abs(LIM[k]))
            out.append(f"{k}: D-Qwrong {mu(dq):+.5f}±{se(dq):.5f} UB {ub:.5f} | C-add {mu(ca):+.5f} LB {lb:.5f} | thr {thr:.5f} {'pass' if ub<thr else 'FAIL'}")
        print(f"NA n={n} "+"; ".join(out))
