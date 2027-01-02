"""The possible bias of a score's slope, from the formula of least squares and without the library's loadings. Difference scale.
slope = cov(S, E[Y|1,W] - E[Y|0,W]) / var(S), so its derivative in the arm means is (S - mean S) / var S, and minus that.
python slope.py   (library root, src on the path)"""
import sys,warnings; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
import numpy as np
from cleverly.effect_curves import score_assessment
from tests.unit.test_score_assessment_tmle import six,six_scores
fit,data,frame=six(g_bounds=(.3,.7)); S=six_scores(frame,("S","SB")); g=np.asarray(fit.nuisance.propensity.values); gb=np.clip(g,.3,.7); arms=list(fit.nuisance.arms)
import cleverly.effect_curves as ec
keep={}; old=ec._SilentScores
def spy(*a,**k): keep["q"]=a[3]; return old(*a,**k)
ec._SilentScores=spy
for c in(.1,1.,10.):
    s=c*np.asarray(S["S"]); rep=score_assessment(fit,data,{"S":s,"SB":S["SB"]}); e=list(rep.estimates.values())[2]; q=keep["q"]
    h=(s-s.mean())/s.var(); out=[]
    for j,(arm,sign) in enumerate(((1.,1),(0.,-1))):
        v=sign*h*(1-g[:,arms.index(arm)]/gb[:,arms.index(arm)]); p,m=np.maximum(v,0),np.maximum(-v,0)
        out.append(max(np.mean(p*(1-q[:,j])+m*q[:,j]),np.mean(p*q[:,j]+m*(1-q[:,j])))/e.std_error)
    print("score times",c,"by the formula",np.round(out,3),"library",[round(r.bias/e.std_error,3) for r in e._readings])
