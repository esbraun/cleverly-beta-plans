from cleverly.validation.drtmle import CorrectionRow,CorrectionCheck
from cleverly.validation.score import _correction_rows
from cleverly._support import score_reason
from types import SimpleNamespace
rows=tuple(CorrectionRow(0,1.,"1",k,x,x,0,True) for k,x in [("D*_Q",-7.),("D*_g",2.)])
c=CorrectionCheck(rows,1.,1e-8,100,10.,cross_fitted=False)
d=_correction_rows(c,n_repeats=1)
print(score_reason(SimpleNamespace(rows=d)).split(". The estimate")[0])
print(max((abs(r.score)/r.threshold,r.name) for r in d if not r.passed))
