from tests.unit.test_positive_observations import fit,SDR
from cleverly.estimators.serialize import dumps,loads
import numpy as np
for options in ({'known':True},{'mixed':True},{'engine':SDR},{'cluster':True}):
    for settings in ({'n_bootstrap':3,'n_jobs':1},{'n_folds':5,'repeats':3}):
        try:
            fit_result=fit(80,**options,**settings)
            result=loads(dumps(fit_result))
            for item in result.estimates.values():
                assert item.positive_count==480
                np.testing.assert_array_equal(item.influence_curve[480:],0.)
            frame=result.diagnostics.truncation_curve([.01]).to_frame()
            print(options,settings,'replay rows',len(frame),flush=True)
        except ValueError as e:
            print(options,settings,type(e).__name__,str(e)[:150],flush=True)
