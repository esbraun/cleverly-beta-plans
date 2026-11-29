# Expected readings of the two riesz-direct cells that pair a non-dense dictionary with the declared
# rev-3 FLEX (vanishing penalty, k(n) interior knots): C-fixed (fixed main-terms dictionary, DL-point)
# and R-additive (rev-1 additive dictionary, DL-na). Limit ATE bias A_n with FLEX's population limit
# at each rung (penalty 1e-3/n_train per unit mass), in SD units at n; and the SE ratio of the
# reported (curve-only) SE when the omitted first-order term c' I^{-1} S_Q is added
# (rev-2 flexvar.py method: c = E[(alphabar - alpha0) dQ/dbeta], I the FLEX information).
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
def popdense(k):
    T=np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1); return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
main=np.column_stack([np.ones_like(u1),u1,u2,W3])
for cell,law,dic in (("C-fixed","DL",main),("R-additive","NA",additive(8))):
    lg,lq=LAWS[law]; g1=ex(lg()); Q={a:ex(lq(a)) for a in (1,0)}; PA={1:g1,0:1-g1}; ate=np.sum(pw*(Q[1]-Q[0]))
    for n in (1000,2000,4000):
        m=int(0.9*n); k=flex_k(m); D=popdense(k); p=D.shape[1]; phis={}; bias=0
        for a in (1,0):
            w=pw*PA[a]; qa=Q[a]; abar=proj(dic,1/PA[a],w)
            Qb=ex(D@ridge_logit(D,qa,w,1e-3/m)); t=np.sum(w*(abar-1/PA[a])*(qa-Qb)); bias+= t if a==1 else -t
            I=(D*(w*qa*(1-qa))[:,None]).T@D; c=(D*(w*(abar-1/PA[a])*qa*(1-qa))[:,None]).sum(0)
            phis[a]=D@np.linalg.solve(I+1e-12*np.eye(p),c)
        vD=0; vT=0
        for a in (1,0):
            qa=Q[a]; sg=1 if a==1 else -1
            for y,py in ((1,qa),(0,1-qa)):
                pr=pw*PA[a]*py; Dv=(Q[1]-Q[0]-ate)+sg*(y-qa)/PA[a]; vD+=np.sum(pr*Dv**2); vT+=np.sum(pr*(Dv+sg*phis[a]*(y-qa))**2)
        print(f"{cell} {law} n={n} k={k} p/arm={p}: limit ATE bias {bias/np.sqrt(vD/n):+.4f} SD; SE ratio {np.sqrt(vD/vT):.3f}")
