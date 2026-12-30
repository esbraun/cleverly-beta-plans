"""Independent ordinary v extreme units, no nuisance change."""
from reproduce import fit, frame, pattern, np, warnings
from collections import Counter
warnings.simplefilter("ignore")
c = Counter()
for i in range(40):
    d = frame(pattern(1200, 0., 1.), seed=i)
    base = fit(d, fixed=True)
    for u in (0.1, 10., 1e-12, 1e12):
        a = fit(d.assign(S=d.S*u), fixed=True)
        e = a["calibration[S]"]
        b = base["calibration[S]"]
        for k, v in dict(rank=a.span["rank"]<2, moved=abs(e.psi*u-b.psi)>1e-8,
                         se=abs(e.std_error*u-b.std_error)>1e-8,
                         supported=a.status=="supported",
                         excludes=not e.ci[0]*u<=b.psi<=e.ci[1]*u).items():
            c[u,k]+=int(v)
print(c)
