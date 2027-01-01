"""Compare all shown study readings and public estimates on independent fixtures."""
import warnings,hashlib
from tests.studies import learned_rule_fold_covariance_properties as f,learned_rule_optimal_regret_properties as r
from tests.studies import few_cluster_arm_means_ltmle as j
from dataclasses import asdict
from unittest.mock import patch

def fingerprint(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()

for m,names in [(f,["no_effect","constant_effect","fold_targeting","levels","strata","weights","clusters_30","clusters_200","five_splits","no_effect_500_rows"]),(r,["covariates_2","covariates_20","contrasts_reversed","weights","strata","levels","small_constant_effect"])]:
    for i,name in enumerate(names):
        c=m.law.CELLS[name]
        public=[]
        original=m.law.fit
        def capture(*args):
            results=original(*args)
            for result in results.values():
                public.extend((key,e.inference,str(getattr(e,"support",None)),e.psi,e.plugin_interval,e.plugin_std_error) for key,e in result.estimates.items())
            return results
        with warnings.catch_warnings(record=True) as log,patch.object(m.law,"fit",capture):
            warnings.simplefilter("always")
            fitted=m.law.measured(c,m.law.draw(c,870200+i),870300+i)
        data=asdict(fitted)
        for group in ["readings","calls"]:
            for item in data.get(group,{}).values():
                assert not item.pop("withheld",False)
        rows=m.draw_rows(name,fitted,(0,1))
        for row in rows:
            assert not row.pop("withheld",0)
        print(name,len(rows),fingerprint((public,data,rows,[(w.category.__name__,str(w.message)) for w in log])))
for sizes in j.SIZE_LAWS:
    rows=j.fit_rows(sizes,5,0,j.draw(sizes,5,870121),budget=1)
    print(sizes,len(rows),rows[0]["estimate"],fingerprint(rows))
