import warnings,numpy as np
from unittest.mock import patch
from tests.unit.test_policy_ratio_interval import test_fraction_solve_totals
from cleverly.estimators import TMLE,DRTMLE,CTMLE
from cleverly.exceptions import CapabilityError
warnings.simplefilter("ignore")
for mode,cls in [("ctmle",CTMLE),("drtmle",DRTMLE),("oat",CTMLE),("strata",TMLE),("stack",TMLE),("repeat",TMLE),("fold",TMLE)]:
    original=cls.fit
    def grouped(self,d,**kw):
        if mode=="fold": d=d.iloc[:len(d)//4*4].copy()
        d["Z"]=np.arange(len(d))//4
        if mode in ("fold","stack"): self.n_folds=5
        fitted=original(self,d,id="Z",**kw)
        for repeat in fitted.single().repeats:
            for k,x in repeat.estimates.items():
                if k.startswith(("par","paf")):
                    print(mode,k,x.inference,x._contrast is not None and x._contrast.grouped)
                    assert x._contrast is not None and x._contrast.grouped
        return fitted
    with patch.object(cls,"fit",grouped):
        try: test_fraction_solve_totals(mode)
        except CapabilityError as err: print(mode,"refused",str(err))
