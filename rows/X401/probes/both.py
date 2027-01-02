"""Randomized at both visits. Both policies take the uncommon second treatment."""
from collections import Counter
from check import np, pd, fit, read, SDR, warnings, process_time


def panel(i):
    r = np.random.default_rng([0xF4A810E1, 0xC1403371, i, 131404])
    w,a = r.integers(2,size=(2,2400))
    y = r.random(2400)<.2
    b = np.where(y,np.nan,(r.random(2400)<.06)*1.)
    z = y | (r.random(2400)<np.where(a,.055,.001))
    return pd.DataFrame(dict(W=w,A=a,B=b,Y1=y*1.,Y2=z*1.,wt=1.,late=True,both=True))


if __name__ == "__main__":
    start = process_time()
    c = Counter()
    for i in range(200,3200):
        d = panel(i)
        if d.Y2[d.B==1].sum() or d.A[d.B==1].nunique()!=2:
            continue
        if not c:
            print(i, d.loc[d.B==1,"A"].value_counts().to_dict())
            read(d,SDR,True)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                e = fit(d,SDR).estimates["msm_regimen[a]"]
            except Exception as exc:
                c[type(exc).__name__]+=1
                continue
        c[e.inference, e.ci[0]<=.8*(.055-.001)<=e.ci[1] if e.inference=="influence_curve" else None]+=1
    print(c,process_time()-start)
