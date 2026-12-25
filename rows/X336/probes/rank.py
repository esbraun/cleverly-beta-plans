import numpy as np
from cleverly.effect_curves import _log_ratio_numerators
from cleverly._pooled_targeting import arm_span_basis
g=np.arange(2000)
def r(scores,b):
    t,q=_log_ratio_numerators(scores,b); return t.shape[1],arm_span_basis(t,q,None)[0].shape[1]
b=(np.array([.1,.4]),); print("log ratio, 2-valued score: columns, rank",r([(g%2)*1.],b),"patterns 2")
print("3-valued:",r([(g%3)*.5],b),"patterns 3"); print("5-valued:",r([(g%5)*.25],b),"patterns 5")
print("two 2-valued:",r([(g%2)*1.,(g//2%2)*1.],b+(np.array([.2,.3]),)),"patterns 4")
