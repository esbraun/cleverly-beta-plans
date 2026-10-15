import numpy as np
from tests.studies import canonical_mtp_boundaries as s
from tests.studies import mtp_boundaries_common as c
for law, labels in (("B", c.B_LABELS), ("B_atom", c.B_ATOM_LABELS)):
    frame = c.SAMPLERS[law](2000, 11)
    r = s.fit(frame, law, labels, outcome="correct")
    w1,w2,a1,l2,a2 = (frame[k].to_numpy() for k in ("W1","W2","A1","L2","A2"))
    u=c.upper(w2)
    p = c.p_atom(w1,l2) if law=="B_atom" else None
    for lab in labels[1:]:
        nr = r.fits[lab].node_ratio
        e1 = c.node_ratio(lab,1,a1,c.mean1(w1,w2),u)
        e2 = c.node_ratio(lab,2,a2,c.mean2(w1,w2,a1,l2),u,p)
        for k,e in ((0,e1),(1,e2)):
            gap = np.abs(nr[:,k]-e)
            print(law, lab, k+1, "median gap", np.median(gap), "max", gap.max(), "mean ratio", nr[:,k].mean(), e.mean())
