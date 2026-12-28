"""Finding 2: how often the probe's loading and the exact one decide apart. usage: boundary.py <csv of score.py> [...]"""
import sys,pandas as pd
t=pd.concat([pd.read_csv(f).assign(f=f) for f in sys.argv[1:]]); t=t[t.shown.astype(bool)]; d=(t.old>.1)!=(t.m0>.1); print('decisions apart',int(d.sum()),'of',len(t)); print(t[d].groupby(['law','case'])['cov'].agg(['size','mean'])); print(t.assign(d=d,big=(t.old-t.m0).abs()>.01).groupby('law')[['d','big']].sum())
