from sweep import *
for row in ("G13.in_sample","G17.three_arm","G12","G27","G13.cross_fitted","G48.in_sample"):
    e,d,k=case(row)
    for n in (None,300,200):
        dd=d if n is None else (d.iloc[:n] if hasattr(d,'iloc') else d.subset(np.arange(n)))
        try: r=fit(e,dd,k)
        except Exception as x: continue
        c=comps(r); mm=[a for a,b in c.items() if b[0]!=b[2]]
        print(row,n,"few",sum(map(few,r.estimates.values())),"component label differs from level",len(mm),"of",len(c),[ (a[1],c[a][0],c[a][2]) for a in mm[:1]])
