from repro import data, fit, models, pd, np
from itertools import product

def cohort(a,b,w,v):
    # In each baseline stratum 128 out of 4*a treated, 2*b survivors, 64 follow.
    rows = []
    for x,t in product(range(2),range(2)):
        for i in range(128 if t else 4*a-128):
            event = i >= 2*b
            follow = i < 64
            rows.append((x,t,np.nan if event else int(follow),float(event),
                         float(event or (not t and i<8)), w if follow else v))
    return pd.DataFrame(rows,columns=data().columns)

if __name__ == "__main__":
    for m in models:
        for a,b in product((62,66),(47,49,51,53)):
            for k,(w,v) in enumerate(((1.,1.),(.3,.1+.2),(.05,1-.95),(.1,.4-.3),(.3,.7-.4))):
                d = cohort(a,b,w,v)
                es = [fit(d,m,i)[0] for i in (None,1041001,1041002,1041003)]
                se = [round(e.std_error,7) for e in es]
                print(m,a,b,k,int(max(se)-min(se)>1e-6),*se,flush=True)
    for m in models:
        for i in (None,1041001,1041002,1041003):
            e,ws = fit(cohort(62,49,.1,.4-.3),m,i)
            print(m,i,e.psi,e.std_error,e.ci,e.inference,e.support.label,ws)
