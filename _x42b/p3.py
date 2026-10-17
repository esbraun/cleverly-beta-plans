import time, sys
sys.path.insert(0, sys.argv[1])
from law import *
f = sample_c(5000, 1000)
plans = P.regimens(P.LABELS, TAU)
eff = CausalStudy(f, design=design()).identify(RegimeContrast(plans, reference="natural_prices"))
t0=time.time(); res = eff.estimate(method=method()); print("ltmle cens s", time.time()-t0)
e = res["ate_regimen[price_up vs natural_prices]"]; print(type(e.support), e.support)
a = res.assess(include_refits=True, arguments={"truncation_curve": {"bounds":[0.01,0.05,0.1, 0.2]}})
led=a.to_frame(); print(led.columns.tolist()); print(led[["surface","check","status"]].to_string())
try:
    c=a.report("truncation_curve"); print(c.to_frame().round(4).to_string())
except Exception as e: print("CURVE", type(e).__name__, str(e)[:500])
print(a.report("support").to_frame().round(3).to_string())
print(led.loc[led.check=="truncation_curve", ["detail","next_steps"]].to_string())
try:
    print(res.diagnostics.truncation_curve(bounds=[0.01,0.05]).to_frame())
except Exception as e: print("DIRECT", type(e).__name__, str(e)[:800])
