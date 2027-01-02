from reach import *
warnings.simplefilter("ignore")
r=spaced.__wrapped__()[1](1e-150)
keys=["risk_regimen["+k+" @ t=1]" for k in ("mix","fixed")]
for es in [r.estimates,{k:r[k] for k in keys}]:
    for d in [1,1e-150]:
        print("grid",d,summary(linear_functional(es,dict(zip(keys,[d,-d])),n=r.n,name="d",scale="difference")))
f=fit()
for t in [1,2,3]:
    names=[k.replace("3",str(t)) for k in (a,b)]
    p=f.contrast(lambda x:x[0]-x[1],names)
    q=f.contrast(lambda x:x[0]-x[1],names,transform=T)
    print(t,summary(p),summary(q),bool(q.components))
    for delta in [1e-9,1.1e-9,1.5e-9,2e-9,1e-8]:
        h=f.contrast(lambda x:x[0]-(1-delta)*x[1],names)
        print(delta,h.inference,bool(h.components),len(h._level_records))
