from tests.unit.test_level_bound import spaced, _gain
r,_ = spaced.__wrapped__()
names = ['risk_regimen[fixed @ t=1]', 'risk_regimen[mix @ t=1]']
first = 'rmst_regimen[mix vs fixed @ t=2]'
for es in [r.estimates, {first:r[first],**r.estimates}]:
    x = _gain(es,names,1.0)
    print(x.ci, 'bootstrap attached', x.bootstrap is not None)
