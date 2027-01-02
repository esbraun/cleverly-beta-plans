import json
from tests.unit.test_truncation_label import _fit
fit=_fit()
low=float(fit.config.g_bounds[0])
for _,row in fit.diagnostics.truncation_curve([0.2,low]).to_frame().iterrows():
    name=row['estimand']
    print(name,row['bound'],row['upper_bound'],row['fitted_lower_bound'],row['fitted_upper_bound'],row['is_fitted_bound'])
    for a,b in zip(json.loads(row['cautions']),fit[name].to_dict()['cautions']):
        print({k:(a[k],b[k]) for k in a if a[k]!=b[k]})
