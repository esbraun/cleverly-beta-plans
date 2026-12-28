"""R6: move of a registered log-ratio cell (projection_evidence pooled_crr_4k: its law, size and learners), 40 fresh draws.
Run from a cleverly-tmle checkout: PYTHONPATH=. python registered_cell_move.py"""
import numpy as np
from multiprocessing import Pool
import tests.studies.projection_evidence as S
import cleverly.estimators.targeting as T
MINE=T.fitted_shift
def coef(d,o,n): return float(np.max(np.abs(n-o)))/(1+float(np.max(np.abs(o))))
G=next(g for g in S.GROUPS if g.label=="pooled_crr_4k")
def f(s):
    x=S.sample(G.law,G.n,np.random.default_rng(s)); out=[]
    for shift in (coef,MINE):
        T.fitted_shift=shift
        r=S.fit_projection(G,x,s); out.append([(e.psi,e.std_error if hasattr(e,"std_error") else e.plugin_std_error) for e in r.estimates.values()])
    return np.array(out)
if __name__=="__main__":
    with Pool(2) as p: a=np.array(p.map(f,range(40)))
    print("largest move: estimate",np.abs(a[:,0,:,0]-a[:,1,:,0]).max(),"in SE",(np.abs(a[:,0,:,0]-a[:,1,:,0])/a[:,1,:,1]).max(),"; fits that moved at all",int((a[:,0]!=a[:,1]).any((1,2)).sum()),"of 40")
