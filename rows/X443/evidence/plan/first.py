from trial import *
warnings.simplefilter("ignore")
unit,at=spaced.__wrapped__()
for d in [1,1e-150]:
    r=at(d)
    for k,p in r.estimates.items():
        if p.components and "t=1" in p.components[0].name:
            print(d,k,summary(p),p.acceleration,p.small_sample_df)
    keys=["risk_regimen["+k+" @ t=1]" for k in ("mix","fixed")]
    print("fresh",summary(r.contrast(lambda x:x[0]-x[1],keys)))
