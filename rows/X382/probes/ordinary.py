"""Look for lost intervals or estimates on ordinary iid draws, no forced events."""
import trial as t


def affected(d):
    m = (d.A==1)&(d.Y1==0)
    return d.Y2[m].nunique()==2 and d.Y2[m & (d.wt>0)].nunique()==1

keys = [i for i in range(200) if affected(t.sample(i))]
print("Exposed of 200",keys,flush=True)
for phase in ("base","deleted","trial"):
    if phase=="trial":
        t.patch()
    for cls, msm in [(t.SDR,False),(t.LTMLE,False),(t.LTMLE,True)]:
        answers=[]
        for i in keys:
            d = t.sample(i)
            if phase=='deleted':
                d=d[d.wt>0].reset_index(drop=True)
            try:
                a=t.run(d,cls,msm)
                answers.append(tuple(v[2] for v in a))
                if i==keys[0]:
                    print(phase,cls.__name__,msm,i,a,flush=True)
            except Exception as exc:
                if i==keys[0]:
                    print(type(exc).__name__,str(exc)[:300],flush=True)
                answers.append(type(exc).__name__)
        print(phase,cls.__name__,msm,{k:answers.count(k) for k in set(answers)},flush=True)
