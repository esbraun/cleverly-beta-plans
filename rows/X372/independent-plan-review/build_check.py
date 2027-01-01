"""Build against my prototype of the plan (independent copy of the rule): same states, steps, verdicts, reported bound."""
import sys; sys.argv=['x','none']
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X372/independent-plan-review')
from guard import *
from rev2dat import dat
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import hazard as H
import subprocess,types
old=types.ModuleType('oldh'); src=subprocess.run(['git','-C','/home/user/cleverly-tmle','show','ab7b9df6:src/cleverly/longitudinal/hazard.py'],capture_output=True,text=True).stdout
i=src.index('def walk_curve('); j=src.index('# ------------------------------------------------------------------ isotonic',i)
body=src[i:j].replace("relative_score(score.reshape(-1), scale.reshape(-1))","guard(state,inputs,horizons,combination,score,scale,tol)")
ns=dict(vars(H),guard=guard); exec("from __future__ import annotations\n"+body,ns); proto=ns['walk_curve']
ns0=dict(vars(H)); exec("from __future__ import annotations\n"+src[i:j],ns0); main=ns0['walk_curve']
bad=0
for kind in ('age','year','two','twow','tiny','overlap','heavy','rareshift'):
    for s in (1,2):
        for extra in ({},dict(iterate='best'),dict(stopping='scaled_var')):
            o=[]
            for w in (H.walk_curve,main if 'stopping' in extra else proto):
                with patch.object(H,'walk_curve',w): r,e,f,_=run(dat(kind,s),0,outcome_learner=LogisticRegression(),**extra)
                o.append((e.psi,e.plugin_std_error,f.n_iter,f.converged,f.trace[-1],f.coding_bound,f.score.tobytes()))
            a,b=o
            same=a[0]==b[0] and a[1]==b[1] and a[2:4]==b[2:4] and a[6]==b[6]
            bnd=(a[5] is None) if 'stopping' in extra else (a[5] is None or abs(a[5]-b[4])<=1e-9*max(b[4],1e-30) or max(a[4],a[5])==b[4])
            if not(same and bnd): bad+=1; print('DIFF',kind,s,extra,a[:6],b[:6])
print('compared 48, different',bad)
