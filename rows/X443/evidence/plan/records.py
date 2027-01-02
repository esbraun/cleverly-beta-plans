from reach import *
warnings.simplefilter("ignore")
unit,at=spaced.__wrapped__()
for d in [1.,1e-75,1e-110,1e-150]:
    r=at(d)
    for k,p in r.estimates.items():
        if p.components and "t=1" in p.components[0].name:
            print(d,k,p.inference,p._level_loss,p._unit,p._unit_variance,p.variance,p.acceleration,p.small_sample_df,p._fold_diagnostic,p._added)
