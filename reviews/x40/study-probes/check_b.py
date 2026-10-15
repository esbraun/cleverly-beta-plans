import time
import numpy as np
from tests.studies import mtp_boundaries_common as c
t=time.time()
for lab in c.B_LABELS: print(lab, repr(c.truth(lab,"B")))
for lab in c.B_ATOM_LABELS: print(lab, repr(c.truth(lab,"B_atom")))
print("truth s", time.time()-t)
print("p2 share", c.share_at_least(lambda u: u-1, 1), c.share_at_least(lambda u: u-1, 2))
ov=lambda a,u: (c._branches(a,u)>=1.5)&(c._branches(a,u)<4)
print("p4 overlap", c.mass_where(ov,1), c.mass_where(ov,2))
print(c.outcome_bounds(), c.atom_probability_bounds())
pa = c.atom_history_expectation(lambda p,s: p)
pre = c.atom_history_expectation(lambda p,s: (1-p)*s)
print("p mean", pa, "preimage", pre, "assigned", pa+pre)
print("ratio mean", c.atom_history_expectation(lambda p,s: c.atom_ratio(p,s)), "share>2", c.atom_history_expectation(lambda p,s: (c.atom_ratio(p,s)>2).astype(float)), "sup", c.atom_ratio_supremum())
for lab in ("p1","p2","p3","p4","p5"): print(lab, c.contrast(lab))
t=time.time()
for lab in ("p1","p2","p3","p4","p5"): print(lab, "sd", c.contrast_sd(lab, 50_000))
print("sd s", time.time()-t)
