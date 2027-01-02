"""The caution on the slope of a score must not move when the score changes units. Reading = possible bias from the limits over the standard error, worst arm."""
import sys,warnings; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
import numpy as np
import cleverly.effect_curves as ec
from tests.unit import test_score_assessment_tmle as T
for c,s in((0,1.),(0,.1),(0,10.),(3,1.)):
    fit,data,frame=T.six(g_bounds=(.3,.7)); scores=T.six_scores(frame,("S","SB"))
    scores={k:c+s*np.asarray(v,dtype=float) for k,v in scores.items()} if isinstance(scores,dict) else scores
    rep=ec.score_assessment(fit,data,scores,scale="log_ratio" if "log" in sys.argv else "difference")
    print("score times",s,"plus",c,{n.split("[")[0]+"["+n.split("[")[-1]:[round(r.bias/e.plugin_std_error,3) for r in e._readings] for n,e in list(rep.estimates.items())[:3]},"slope and its SE",[round(float(x),4) for x in(list(rep.estimates.values())[2].psi,list(rep.estimates.values())[2].std_error)])
