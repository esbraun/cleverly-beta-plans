from proto import *
# the two places that print the remainder of a declared stopping rule, on one fit whose reported variance holds an added part
from dataclasses import replace
from cleverly.estimators import _point_summary as P
from cleverly.validation import score_check
from cleverly.inference.influence import ParameterEstimate as PE
d,g=law(1000,1); res=fit(d,g,stopping="scaled_var",cv_evaluation=False); k=list(res.estimates)[0]
e=res.estimates[k]; e2=replace(e,influence_curve=e.influence_curve+1e-3) if False else e
# force a visible remainder: shift the curve by .02 SE*n-scale mean, then add 53% to the reported variance only
s=.02*e.std_error; base=replace(e,influence_curve=e.influence_curve+s); full=replace(base,variance=1.53*e.variance)
for nm,x in (("today",base),("reported SE with the added part",full)):
    r=replace(res,estimates={k:x}); 
    notes=[n for n in P._score_notes(r) if "remainder" in str(n)]
    row=[q for q in score_check(r).rows if q.name==k][0]; print(nm,"| summary note:",str(notes)[:330],"| score_check residual_se",round(row.residual_se,4))
