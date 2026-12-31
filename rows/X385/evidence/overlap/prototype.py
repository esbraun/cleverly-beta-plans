"""In-memory probe for controlled fixtures only. No production status provenance.
Apply only on designs where the only constant status can be a level hit.
"""
import numpy as np
from dataclasses import replace
from cleverly.inference.influence import ParameterEstimate as P
from cleverly.inference._hidden import hidden_variance
from cleverly._inference_status import CONSTANT_ARM_CELL_STATUS, CONSTANT_NODE_STATUS

old=P.__post_init__
constant={CONSTANT_ARM_CELL_STATUS,CONSTANT_NODE_STATUS}
def eligible(e):
    if e.outcome_family!='binomial' or not e.components or e.scale!='difference' or not e.supplies_inference:return False
    a,b=(x._record for x in e.components)
    if a is None or b is None or a.splits or b.splits or not a.compatible(b) or a.identical(b):return False
    if e.interval_scale!='skew_t' or e._difference_arms() is None or e._mover_arms() is not None:return False
    h=hidden_variance(a,b,e.alpha)
    d=max(0.,h-(0 if e.node is None else e.node.node_variance))
    return np.isfinite(h) and e._hidden==e._added==d and np.isfinite(e.ci).all()

def probe(e):
    if e.components and e.inference in constant and e.scale=='difference':
        arms=tuple(replace(x,inference='influence_curve') if x.inference in constant else x for x in e.components)
        candidate=replace(e,inference='influence_curve',components=arms)
        seen.append((candidate,eligible(candidate)))
        if seen[-1][1]:
            object.__setattr__(e,'inference',candidate.inference)
            object.__setattr__(e,'components',arms)
    old(e)
seen=[]
def install():
    P.__post_init__=probe
