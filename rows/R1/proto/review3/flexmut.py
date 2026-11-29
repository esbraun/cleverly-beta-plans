# Review 3: the FLEX design test's mutation witness. With the REV-3 knot rule k(m), compare FLEX's
# population limit at the declared penalty (1e-3 total, i.e. 1e-3/m per unit mass) with the rev-2
# per-observation penalty (1e-3 per unit mass): ||Qbar - Q0|| per arm, and the "implied remainder"
# E[(alphabar_p - alpha0)(Q0 - Qbar)] with the cosine projection alphabar_p (the design test's
# second clause), in SD units.  Run from any directory.
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
def popdense(k):
    T=np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
def cosq(J):
    T=np.einsum('ni,nj->nij',cosb(u1,J),cosb(u2,J)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
for law in ("DL","NA"):
    lg,lq=LAWS[law]; g1=ex(lg()); Q0={a:ex(lq(a)) for a in (1,0)}; PA={1:g1,0:1-g1}; V=variances(law)['ate']
    for n in (1000,2000,4000):
        m=int(0.9*n); k=flex_k(m); J=max(4,int(m**0.2)); D=popdense(k); out=[]
        for name,lam in (("declared",1e-3/m),("rev-2 per-obs",1e-3)):
            errs=[]; rem=0
            for a in (1,0):
                w=pw*PA[a]; Qb=ex(D@ridge_logit(D,Q0[a],w,lam)); errs.append(np.sqrt(np.sum(w*(Qb-Q0[a])**2)))
                ab=proj(cosq(J),1/PA[a],w); t=np.sum(w*(ab-1/PA[a])*(Q0[a]-Qb)); rem+= t if a==1 else -t
            out.append(f"{name}: ||Qbar-Q0|| {errs[0]:.4f}/{errs[1]:.4f}, implied remainder {rem/np.sqrt(V/n):+.4f} SD")
        print(f"{law} n={n} k={k}: "+" | ".join(out))
