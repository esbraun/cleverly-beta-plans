import time, warnings, numpy as np
warnings.simplefilter("ignore")
from tests.studies import canonical_mtp_pricing as P
for est in ("ltmle","sdr"):
    frame, truth = P.draw_scenario(f"pricing_{est}_tau5", 5000, 0)
    t0=time.time()
    res=P.fit(frame,5,estimator=est,alpha=P.PRIMARY_ALPHA if est=="ltmle" else None)
    dt=time.time()-t0
    e=res["ate_regimen[price_down vs natural_prices]"]
    print(est, "fit s", round(dt,2), e.psi, e.std_error, None if e.influence_curve is None else e.influence_curve.shape)
r=__import__('pandas').read_parquet('tests/canonical/mtp_pricing/replicates.parquet')
print(r[(r.scenario.str.endswith('tau5'))&(r.replicate==0)&(r.estimand=='ate_regimen[price_down vs natural_prices]')][['implementation','scenario','estimate','std_error']])
