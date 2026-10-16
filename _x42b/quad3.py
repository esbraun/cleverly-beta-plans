import sys, itertools, numpy as np
import tests.studies.mtp_pricing_common as P
from scipy.stats import norm
def quad3(label, k, kw, revenue=False, maps=P.MAPS):
    d = maps[label]
    w, ww = P._plain(kw, -P.W_BOUND, P.W_BOUND)
    ww = ww * norm.pdf(w) / (norm.cdf(P.W_BOUND) - norm.cdf(-P.W_BOUND))
    total = 0.0
    # shapes: w (W,), a1 (K1,), a2 (K2,), a3 (K3,)
    for l1 in (0.0,1.0):
        p1 = P.p_engaged(w, 0.0, 0.0); m1 = ww*(p1 if l1 else 1-p1)            # (W)
        a1, wa1 = P._dose_nodes(l1, k)
        g1 = P.tn_pdf(a1[None,:], P.price_mean(w[:,None], l1, 0.0), P.lower(l1), P.upper(l1))  # (W,K)
        gap1 = d(a1, l1) - P.centre(l1)                                        # (K)
        M1 = m1[:,None]*wa1[None,:]*g1                                          # (W,K1)
        for l2 in (0.0,1.0):
            p2 = P.p_engaged(w[:,None], gap1[None,:], l1)
            M2 = M1*(p2 if l2 else 1-p2)                                         # (W,K1)
            a2, wa2 = P._dose_nodes(l2, k)
            g2 = P.tn_pdf(a2[None,None,:], P.price_mean(w[:,None,None], l2, gap1[None,:,None]), P.lower(l2), P.upper(l2))
            gap2 = d(a2, l2) - P.centre(l2)
            M2b = M2[...,None]*wa2[None,None,:]*g2                               # (W,K1,K2)
            for l3 in (0.0,1.0):
                p3 = P.p_engaged(w[:,None,None], gap2[None,None,:], l2)
                M3 = M2b*(p3 if l3 else 1-p3)
                a3, wa3 = P._dose_nodes(l3, k)
                g3 = P.tn_pdf(a3[None,None,None,:], P.price_mean(w[:,None,None,None], l3, gap2[None,None,:,None]), P.lower(l3), P.upper(l3))
                asg = d(a3, l3)
                lag = gap1[None,:,None,None] + gap2[None,None,:,None]
                val = P.purchase(w[:,None,None,None], l3, asg[None,None,None,:]-P.centre(l3), lag)
                if revenue: val = val*asg[None,None,None,:]
                total += float(np.sum(M3[...,None]*g3*wa3*val))
    return total
if __name__=="__main__":
    for lab in P.LABELS:
        for rev in (False, True):
            a=quad3(lab, 12, 32, rev); b=quad3(lab, 20, 48, rev)
            key=("er" if rev else "ey")+f"[{lab}]"
            print(key, round(a,8), round(b,8), "diff", f"{a-b:.2e}", "MC pin", P.TRUTHS[3][key])
