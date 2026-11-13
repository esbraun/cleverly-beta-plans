"""Exact-law moments of the EIF of ey[p4] and ate[p4 vs natural] on law B, by quadrature."""
import sys, numpy as np
from tests.studies import mtp_boundaries_common as B
order=int(sys.argv[1])
label=sys.argv[2]
d1,d2=B.MAPS[label]
psi4=B.truth(label,'B'); psi0=B.truth('natural','B')
w1n,ww=B.w1_nodes(order)
mom={k:np.zeros(5) for k in ('ey','ate')}
for w2 in (0.0,1.0):
    u=float(B.upper(w2))
    extra=(1.0,1.5,4.0,u-1.5)
    a1,wa1=B.dose_nodes(u,order,extra)
    W=w1n[:,None]; A1=a1[None,:]
    f1=B.tn_pdf(A1,B.mean1(W,w2),u)
    r1=B.node_ratio(label,1,A1,B.mean1(W,w2),u)
    WW=np.broadcast_to(W,(w1n.size,a1.size)).ravel(); AA=np.broadcast_to(A1,(w1n.size,a1.size)).ravel()
    m1o=B.first_regression(label,'B',WW,np.full(WW.size,w2),AA,order).reshape(w1n.size,a1.size)
    m1p=B.first_regression(label,'B',WW,np.full(WW.size,w2),d1(AA,u),order).reshape(w1n.size,a1.size)
    a2,wa2=B.dose_nodes(u,order,extra)
    for l2 in (0.0,1.0):
        pl=B.p_l2(W,A1); pl=pl if l2 else 1-pl
        W3=W[...,None]; A13=A1[...,None]; A23=a2[None,None,:]
        mean2=B.mean2(W3,w2,A13,l2)
        f2=B.tn_pdf(A23,mean2,u); r2=B.node_ratio(label,2,A23,mean2,u)
        m2o=B.outcome_mean(W3,A13,l2,A23); m2p=B.outcome_mean(W3,A13,l2,d2(A23,u))
        base=(m1p-psi4)[...,None]+r1[...,None]*(m2p-m1o[...,None])
        for y in (0.0,1.0):
            py=m2o if y else 1-m2o
            D4=base+r1[...,None]*r2*(y-m2o)
            D0=y-psi0
            weight=0.5*ww[:,None,None]*wa1[None,:,None]*wa2[None,None,:]*f1[...,None]*pl[...,None]*f2*py
            for key,D in (('ey',D4),('ate',D4-D0)):
                for k in range(5): mom[key][k]+=np.sum(weight*D**k)
for key,m in mom.items():
    mass,m1,m2,m3,m4=m
    v=m2-m1**2; c3=m3-3*m1*m2+2*m1**3; c4=m4-4*m1*m3+6*m1**2*m2-3*m1**4
    k=c4/v**2
    print(f"order {order} {key}: mass={mass:.10f} mean={m1:.2e} sd={np.sqrt(v):.5f} skew={c3/v**1.5:.3f} kappa={k:.3f} n_kappa={int(np.ceil((k-1)/0.0625))}")
