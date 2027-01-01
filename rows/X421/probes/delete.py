"""Prototype for valid frame inputs only. Compare against the original sample."""
from unittest.mock import patch
import numpy as np
from check import DoseResponseTMLE, fit, sample

prepare = DoseResponseTMLE._prepared

def active(self, data, **kw):
    w = kw['weights']
    if w and (data[w] == 0).any():
        data = data.loc[data[w] > 0].reset_index(drop=True)
    return prepare(self, data, **kw)

def read(d):
    try:
        z,w = fit(d,None,.5,True)
    except ValueError as e:
        return type(e).__name__,str(e)
    return (w,z.warnings,z.fit_warnings,z.pair_support,z.n_nodes,
            [(x.psi.hex(),x.std_error.hex(),tuple(float(t).hex() for t in x.ci),
              x.inference,x.support.label,x.influence_curve.tobytes())
             for x in z.estimates.values()])

for i in (8,9,14,16):
    d,e = sample(i,980)
    if i == 16:
        a = (d.A-d.A.min())*3/np.ptp(d.A)+1
        e = d.assign(A=a)
        e.loc[a.idxmin(),'wt'] = 0.
        d = e[e.wt>0]
    if i == 14:
        d['wt'] = 1+np.arange(len(d))%3
        e.loc[:979,'wt'] = d.wt
        d,e = d.iloc[::-1],e.iloc[::-1]
    oracle = read(d)
    with patch.object(DoseResponseTMLE,'_prepared',active):
        result = read(e)
        assert result == oracle
        assert read(d) == oracle
    print(i,result[:2] if len(result)==2 else [s.kish for s in result[3]])

d,e = sample(25)
for frame in (d,e):
    frame['Y'] = 1
with patch.object(DoseResponseTMLE,'_prepared',active):
    constant = read(e)
assert constant == read(d)
print('constant',constant[0] if len(constant)==2 else constant[4][0][:2])
from cleverly.learners.density import bin_edges
for scale in (1.,8.):
    a = e.A.to_numpy()[::-1]*scale
    b = bin_edges(a[e.wt.to_numpy()[::-1]>0],20)/scale
    assert np.array_equal(b,bin_edges(d.A,20))
print('units and reverse grid exact',len(b))
