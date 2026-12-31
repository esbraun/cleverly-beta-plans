import pandas as pd,sys
o=pd.read_csv(sys.argv[1]); r=[]
for (l,e),d in o.groupby(["law","est"],sort=False):
    x=dict(law=l,est=e,cover=d.cover.mean())
    for h in (10,12,15,20):
        z=(d.half<h)|(d.reach>1); x[f"fire{h}"]=z.mean(); x[f"n{h}"]=(~z).sum(); x[f"cov{h}"]=d.cover[~z].mean(); x[f"sm{h}"]=((d.cover==0)&~z).mean()
    r.append(x)
print(pd.DataFrame(r).round(3).to_string())
