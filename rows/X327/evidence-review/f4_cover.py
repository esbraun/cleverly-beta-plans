"""Finding 4: coverage of contrast() on a thin modifier when an id column names each row."""
import sys, warnings, numpy as np
from cleverly.exceptions import CleverlyError
from tests.studies import snmm_few_rows as study
from tests.studies import snmm_near_floor as near
from common import fit, MODIFIER
for law in sys.argv[2:]:
    cell=study.CELLS[law]; T=study.truths(law)["modifier"]; R=[]
    for rep in range(int(sys.argv[1])):
        rng=study.sample_rng(law,rep,0,79); fr=study.draw_law(law,rng).assign(id=np.arange(study.N))
        try: r=fit(fr,family=cell.law.family,id="id")
        except CleverlyError: continue
        e=r[MODIFIER]; c=r.contrast(lambda v: float(v[0]),[MODIFIER])
        if not e.supplies_inference: continue
        R.append([e.ci[0]<=T<=e.ci[1], c.ci[0]<=T<=c.ci[1], (c.ci[1]-c.ci[0])/(e.ci[1]-e.ci[0])])
    R=np.array(R,float); print(law,len(R),"cover named %.4f contrast %.4f width ratio median %.3f 5%% %.3f min %.3f; below .98 in %.3f"%(R[:,0].mean(),R[:,1].mean(),np.median(R[:,2]),np.quantile(R[:,2],.05),R[:,2].min(),(R[:,2]<.98).mean()))
