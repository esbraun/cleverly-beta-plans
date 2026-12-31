import pandas as pd,glob
o=pd.concat([pd.read_csv(f) for s in("dev","F","SM") for f in glob.glob(f"{s}-777.csv.gz")]); o["fire"]=(o.r>1)|(o.bias>.65)
print(o.groupby("law",sort=False).apply(lambda d:pd.Series(dict(cover=d.cover.mean(),group=(d.r>1).mean(),limit=(d.bias>.65).mean(),fire=d.fire.mean(),fire25=((d.r>1)|(d.bias>.25)).mean(),half20=(d.dec<20).mean(),silent=(~d.fire).sum(),cover_silent=d.cover[~d.fire].mean(),silent_miss=((d.cover==0)&~d.fire).mean(),today_silent_miss=((d.cover==0)&~d.today).mean())),include_groups=False).round(3).to_string())
