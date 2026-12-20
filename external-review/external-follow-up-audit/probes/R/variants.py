"""Historical close variants, including opposite effects to detect the wrong level."""
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.bases import Additive, Linear, Modifiers, interactions
from cleverly.exceptions import DataError
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

rng = np.random.default_rng(4220)
n = 1800
a, z = rng.integers(0, 2, (2, n))
w = rng.standard_normal(n)
y = rng.binomial(1, .5 + .2 * (2*a-1) * (1-2*z))
frame = pd.DataFrame(dict(y=y, a=a, z=z, w=w, weight=1+.3*np.tanh(w)))
for weight in [None, 'weight']:
    for offset in (0, 1, 10):
        psis = []
        for k in (0, 1):
            d = cl.PointTreatment(outcome='y',treatment='a',adjustment=('w',),
                                  intermediate='z', weights=weight)
            s = cl.CausalStudy(frame.assign(z=offset+z), design=d)
            t = cl.ControlledDirectEffect(intermediate=offset+k, contrast=cl.ATE())
            r = s.identify(t).estimate(outcome_learner=make_pipeline(
                PolynomialFeatures(2,include_bias=False),LogisticRegression(max_iter=500)),
                treatment_learner=LogisticRegression(),intermediate_learner=LogisticRegression(),
                cross_fit=False,random_state=4220)
            psis.append(float(r.to_frame()['psi'].iloc[0]))
        print('X152-F2',weight,offset,'expect same pair at every offset, opposite signs',psis)
for term in ['age:sex','age.sex','age:sex:site']:
    names=['age','sex','site',term]
    order=3 if term.count(':')==2 else 2
    model=interactions(Additive(*(Linear([s]) for s in names)),order=order)
    try:
        cl.ConditionalContrast(Modifiers(names, domains=dict.fromkeys(names, (0., 2.))), model=model)
        actual='accepted'
    except DataError as e:
        actual=str(e).splitlines()[0]
    print('X159-F4',term,'expected','refusal' if ':' in term else 'accepted','observed',actual)
