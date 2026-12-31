import pandas as pd,sys
o=pd.concat([pd.read_csv(f) for f in sys.argv[3:]]); H,C=float(sys.argv[1]),float(sys.argv[2])
o["f"]=(o.half<H)|(o.reach>C); print(o.groupby(["law","est"],sort=False).apply(lambda d:pd.Series(dict(cover=d.cover.mean(),wh=d.cover.isna().mean(),r50=d.reach.median(),h50=d.half.median(),fire=d.f.mean(),n=(~d.f).sum(),silent=d.cover[~d.f].mean(),miss=((d.cover==0)&~d.f).mean())),include_groups=False).round(3).to_string())
