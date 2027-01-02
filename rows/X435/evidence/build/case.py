from tests.unit import test_missingness_tilt_targeted as t
result=t._study_fit(t.SUPPORTED)
for search in (t.STUDIED,t.WIDE):
    args=dict(estimand="ate",use_ci=True,null_hypothesis=-0.9,search=search)
    print(search,result.sensitivity.tipping_gamma(**args),flush=True)
    print(result.sensitivity.run_all(include_retargets=True,arguments={"tipping_gamma":args})["tipping_gamma"].detail,flush=True)
