import sys
import numpy as np
from scipy.special import expit
from cleverly.learners import parametric as p
def trace(f,event,arg):
    if f.f_code is p.logistic_newton.__code__ and event=='exception':
        m=f.f_locals
        print('step, rel, score, condition, iter',max(np.abs(m.get('step',[0]))),
            max(np.abs(m.get('step',[0])))/max(1,max(abs(m['beta']))),max(abs(m['score'])),m['rcond'],m['iterations'])
    return trace
g=np.random.default_rng(0)
x=g.normal(size=400)
a=g.binomial(1,expit(x))
for c,s,y in [(-4,.1,a),(-7,.3,a),(-7,.1,a),(-9,.1,a),(0,1,np.ones(400)),(0,1,x>0)]:
    z=p.ParametricMechanism().design_matrix(expit(c+s*x))
    sys.settrace(trace)
    try: p.logistic_newton(z,y,np.ones(400),label='test')
    except p.DataError: pass
    finally: sys.settrace(None)
    u=(z[:,1]-z[:,1].mean())/z[:,1].std()
    try:
        b,d=p.logistic_newton(np.vander(u,4,increasing=True),y,np.ones(400),label='test')
        print(c,s,d.iterations,d.score_norm,d.reciprocal_condition)
    except p.DataError as e: print(str(e)[:80])

