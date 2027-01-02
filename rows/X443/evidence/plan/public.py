from reach import *
from cleverly.inference.results import smooth_contrast
warnings.simplefilter("ignore")
for share in [.3,.5]:
    f=loads(dumps(fit(share=share)))
    sub=lambda x:x[0]-x[1]
    raw=f["ate_regimen[two vs one @ t=3]"]
    ids={k:f.contrast(lambda x:x[0],[k],scale="level") for k in (a,b)}
    for es in [f.estimates,ids,{**f.estimates,**ids}]:
        p=smooth_contrast(es,sub,[a,b],n=f.n)
        q=smooth_contrast(es,sub,[a,b],n=f.n,transform=T)
        print(share,len(es),summary(raw),summary(p),q.supplies_inference,transform_estimate(p,T).supplies_inference)
    print("raw",len(raw._level_records),raw._level_loss,"derived",[(p.bounds,bool(p._before_level),bool(p._record)) for p in ids.values()])
    if share==.3:
        # Correct slopes of a near subtraction through the public linear interface.
        h=linear(f.estimates,v=1+5.01e-10,w=-1+5.01e-10)
        print("near-linear",summary(h),bool(h.components),len(h._level_records),summary(linear({**f.estimates,"h":h})))
