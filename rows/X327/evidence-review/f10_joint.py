"""Finding 10: coverage given that the estimate is shown, and given that both are shown."""
import sys, warnings, numpy as np
from cleverly.exceptions import CleverlyError
from tests.studies import snmm_few_rows as study
print("cell estimate | returned | withheld | exactly one withheld | cover own-shown, joint-shown | covered in the discordant ones")
for name in sys.argv[2:]:
    cell=study.CELLS[name]; T=study.truths(name); R=[]
    for rep in range(int(sys.argv[1])):
        rng=study.sample_rng(name,rep,0,78); fr=study.draw_law(name,rng)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); r=study.fit(cell,fr,int(rng.integers(2**31)))
        except CleverlyError: continue
        R.append([ (r[study.ESTIMATES[s]].supplies_inference, r[study.ESTIMATES[s]].ci[0]<=T[s]<=r[study.ESTIMATES[s]].ci[1] if r[study.ESTIMATES[s]].supplies_inference else False) for s in cell.estimates])
    R=np.array(R); sh,cv=R[:,:,0].astype(bool),R[:,:,1].astype(bool); both=sh.all(1)
    for j,s in enumerate(cell.estimates):
        a=sh[:,j]; d=a&~both
        print(name,s,"|",len(R),"|",round(1-a.mean(),4),"|",round((sh.any(1)&~both).mean(),4),"|",round(cv[a,j].mean(),4),round(cv[both,j].mean(),4),"|",f"{cv[d,j].sum()} of {d.sum()}")
