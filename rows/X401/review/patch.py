"""Smallest rival: X343's own rule, with its one-value block given the rule-of-three variance
(event distance 1) in place of the block's own variance, which is 0 there. Nothing else changes."""
import numpy as np
from cleverly.inference import _silent_outcomes as S
_old=S._set_variance
def _new(block,counts,code,size):
    if int(counts.sum()-counts[code]): return _old(block,counts,code,size)
    q=(size/np.max(np.abs(size)))**2
    return max(block.variance, min(.25, 3.0/(float(q.sum())**2/float((q**2).sum()))))
def on(): S._set_variance=_new
