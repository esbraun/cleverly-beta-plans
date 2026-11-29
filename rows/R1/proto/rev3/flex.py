# FLEX with a vanishing penalty (B-2). FLEX = logistic (DL, DL-mar, NA) or linear (DL-mtp)
# regression on the tensor cubic B-spline basis (rev 3: k(m) = max(0, floor(m^(1/5)) - 3) interior
# knots on the training size m; rev 2: k(n) = max(3, floor(n^(1/5)) + 1))
# of the ECDF-transformed continuous columns, crossed with the treatment cells (arm-specific fits)
# and the W3 cells, minimizing the SUMMED loss plus (lam/2)||beta||^2 with lam = 1e-3 fixed, so
# the per-observation penalty is lam/(2 n_train) -> 0.
#  A. population limit per arm and rung (quadrature, penalty lam/n_train per unit mass), against
#     the rev-2 declaration (penalty 1e-3 per observation): ||Qbar - Q0|| in L2(P(.|A=a) P(A=a)),
#     plug-in ATE bias, and the implied remainder E[(alphabar_p - alpha0)(Q0 - Qbar)] with the
#     cosine-tensor projection alphabar_p at J(n_train), in SD units at n;
#  B. finite sample (R draws, training fold 0.9 n): ||Qhat - Q0|| per arm and the remainder
#     E[g_a (alphahat - alpha0)(Q0 - Qhat)] (ATE) with alphahat the default learner (CV c1) fitted
#     on the same training rows, in SD units;
#  (cost: flexcost.py, single process)
# usage: flex.py R [rev2]   (rev2: part B with the rev-2 knot rule and the vanishing penalty)
import sys
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
R=int(sys.argv[1]) if len(sys.argv)>1 else 20; NS=(1000,2000,4000); REV2=len(sys.argv)>2
def popdense(k):
    T=np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
def cosq(J):
    T=np.einsum('ni,nj->nij',cosb(u1,J),cosb(u2,J)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
print("A. population limit")
for law in ("DL","DL-mar","NA"):
    base="NA" if law=="NA" else "DL"; lg,lq=LAWS[base]; g1=ex(lg()); Q0={a:ex(lq(a)) for a in (1,0)}
    pi={a:(ex(1.2-0.6*a+0.5*W2) if law=="DL-mar" else np.ones_like(W1)) for a in (1,0)}
    PA={1:g1,0:1-g1}; V=variances(base)['ate']
    for n in NS:
        m=int(0.9*n); J=max(4,int(m**0.2)); out=[]
        for lname,lam,k in (("rev-2 (k=%d, 1e-3 per obs)"%flex_k_rev2(n),1e-3,flex_k_rev2(n)),("rev-3 (k=%d, 1e-3 total)"%flex_k(m),1e-3/m,flex_k(m))):
            D=popdense(k); plug=0; rem=0; errs=[]
            for a in (1,0):
                w=pw*PA[a]*pi[a]; Qb=ex(D@ridge_logit(D,Q0[a],w,lam)); errs.append(np.sqrt(np.sum(w*(Qb-Q0[a])**2)))
                al=1/(PA[a]*pi[a]); ab=proj(cosq(J),al,w); t=np.sum(w*(ab-al)*(Q0[a]-Qb)); rem+= t if a==1 else -t
                pb=np.sum(pw*(Qb-Q0[a])); plug+= pb if a==1 else -pb
            sd=np.sqrt(V/n)
            out.append(f"{lname}: ||Qbar-Q0|| arm1 {errs[0]:.4f} arm0 {errs[1]:.4f}, plug-in ATE bias {plug/sd:+.2f} SD, remainder with alphabar_p {rem/sd:+.4f} SD")
        print(f"{law} n={n} J={J}: "+" | ".join(out))
# DL-mtp: linear FLEX on (F_A(A), u1) x W3, P-smooth policy; approximate span (A = F_A^{-1}(u) is not cubic in u)
from numpy.polynomial.legendre import leggauss
x,wq=leggauss(96); aa,bb=np.meshgrid(x,x,indexing='ij')
M1=np.tile(aa.ravel(),2); MA=np.tile((bb.ravel()+1)/2,2); M3=np.repeat([0.,1.],aa.size); mw=np.tile(np.outer(wq,wq).ravel()/4,2)*0.5
th=1.2*np.tanh(0.9*M1+0.6*M3-0.3); gm=lambda v: 1+th*(v-0.5); jw=mw*gm(MA)
tb=np.sum(mw*th)/np.sum(mw); FA=MA+tb*(MA**2-MA)/2
Qm=lambda a: 1+a+M1-0.5*M1**2+0.6*a*M1+0.4*M3
dA=MA+0.5*MA*(1-MA); hs=gm(1.5-np.sqrt(2.25-2*MA))/np.sqrt(2.25-2*MA)/gm(MA)
V=np.sum(jw*(Qm(dA)-np.sum(jw*Qm(dA)))**2)+np.sum(jw*hs**2)
for n in NS:
    m=int(0.9*n); k=flex_k(m); J=max(4,int(m**0.2))
    T=np.einsum('ni,nj->nij',bs_q(FA,k,False),bs_q((M1+1)/2,k,False)).reshape(len(MA),-1); D=np.column_stack([T*(M3==0)[:,None],T*(M3==1)[:,None]])
    c,*_=np.linalg.lstsq(D*np.sqrt(jw)[:,None],Qm(MA)*np.sqrt(jw),rcond=None); Qb=D@c
    e=np.sqrt(np.sum(jw*(Qb-Qm(MA))**2))
    Tc=np.einsum('ni,nj->nij',cosb(MA,J),cosb((M1+1)/2,J)).reshape(len(MA),-1); q=np.column_stack([Tc*(M3==0)[:,None],Tc*(M3==1)[:,None]])
    ab=proj(q,hs,jw); rem=np.sum(jw*(ab-hs)*(Qm(MA)-Qb))
    print(f"DL-mtp n={n} k={k}: ||Qbar-Q0||={e:.5f} (Y SD 1), remainder with alphabar_p {rem/np.sqrt(V/n):+.4f} SD")
print("B. finite sample, FLEX (lam = 1e-3 total, %s knots), alphahat default learner (CV)"%("rev-2" if REV2 else "rev-3"))
rng=np.random.default_rng(99)
for law in ("DL","NA"):
    g1=ex(LAWS[law][0]()); PA={1:g1,0:1-g1}; Q0={a:ex(LAWS[law][1](a)) for a in (1,0)}; V=variances(law)['ate']
    for n in NS:
        m=int(0.9*n); k=flex_k_rev2(n) if REV2 else flex_k(m); J=max(4,int(m**0.2)); err={1:[],0:[]}; rems=[]; plugs=[]
        for r in range(R):
            W,A,Y=sample(m,law,rng); Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); Fq=flex_basis(Wq,W,k); rem=0; plug=0
            for a in (1,0):
                Qh=ex(Fq@ridge_logit(flex_basis(W[A==a],W,k),Y[A==a])); err[a].append(np.sqrt(np.sum(pw*PA[a]*(Qh-Q0[a])**2)))
                sel,f=cv_fit(Bs*(A==a)[:,None],Bs,rng); ah=Bq@f[sel]
                t=np.sum(pw*PA[a]*(ah-1/PA[a])*(Q0[a]-Qh)); rem+= t if a==1 else -t
                pb=np.sum(pw*(Qh-Q0[a])); plug+= pb if a==1 else -pb
            rems.append(rem); plugs.append(plug)
        sd=np.sqrt(V/n)
        print(f"{law} n={n} k={k} p/arm={Fq.shape[1]}: ||Qhat-Q0|| arm1 {np.mean(err[1]):.4f} arm0 {np.mean(err[0]):.4f}; plug-in ATE bias {np.mean(plugs)/sd:+.3f} SD; remainder {np.mean(rems)/sd:+.4f} SD (mcse {np.std(rems)/np.sqrt(R)/sd:.4f})")
