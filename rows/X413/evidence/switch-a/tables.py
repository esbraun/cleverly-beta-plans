from tests.unit._capability_sweep_support import TMLE, linear_in_sample, _linear_frame
for name in ('ate','att'):
    r=TMLE(**linear_in_sample(estimands=(name,))).fit(_linear_frame(),outcome='Y',treatment='A').single()
    print(str(r.summary()).split('===\n')[2][:400])
    print(r.estimates[name].cautions)
