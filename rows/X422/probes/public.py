from screen import sample, inputs, fit
from base import fit as public

for j in range(1,101):
    d,pair,p=sample("600-0.5-d",7422937900000+j)
    w,keys=inputs("600-0.5-d",d,p)
    small=d.assign(Y=1+.002*d.Y)
    if fit(small,w,keys,True)[3]>1e-10 and fit(small,w,keys,False)[3]<=1e-10:
        print(j,p.min(),p.max())
        for y in (d.Y,d.Y+7,small.Y,small.Y-small.Y.mean()):
            f,warnings=public(d.assign(Y=y),p,True)
            r=f.extra["adaptive_iptw"]
            e=f.estimates["ate"]
            print(r.stop,r.rounds,e.psi,e.std_error,e.ci,warnings,flush=True)
        break
