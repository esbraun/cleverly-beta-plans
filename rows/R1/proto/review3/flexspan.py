# Review 3: is FLEX (rev 3) exercised as a sieve on the riesz-direct laws?  Population limit error
# ||Qbar_k - Q0|| per arm at the declared knot rule and penalty, for the declared DL-point outcome
# law and for the same law with one non-polynomial logit term added (0.6 sin(pi W1), the term g
# already has), at k(m) for the ladder and at larger k.  Run from any directory.
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
def popdense(k):
    T=np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
lg,lq=LAWS["DL"]; g1=ex(lg()); PA={1:g1,0:1-g1}
for name,q in (("declared DL-point",lq),("DL-point + 0.6 sin(pi W1)",lambda A: lq(A)+0.6*np.sin(np.pi*W1))):
    Q0={a:ex(q(a)) for a in (1,0)}; out=[]
    for m,k in ((900,0),(1800,1),(3600,2),(30000,4),(None,8)):
        D=popdense(k); lam=1e-3/(m or 1e6); e=[]
        for a in (1,0):
            w=pw*PA[a]; Qb=ex(D@ridge_logit(D,Q0[a],w,lam)); e.append(np.sqrt(np.sum(w*(Qb-Q0[a])**2)))
        out.append(f"k={k}: {e[0]:.4f}/{e[1]:.4f}")
    print(f"{name}: ||Qbar-Q0|| arm1/arm0 "+"; ".join(out))
