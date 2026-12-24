"""Joint-test readings: rejection of the true coefficients."""
import glob,re,numpy as np,pandas as pd
for g in sorted({re.sub(r'_\d+\.parquet','',f) for f in glob.glob('out2/*')}):
    x=pd.concat([pd.read_parquet(f) for f in glob.glob(g+'_[0-9]*.parquet')]); y=x[x.k=='joint']
    if len(y): print(g[5:],len(y),"terms",int(y.se.iloc[0]),"reference %.4f, at 0.01 %.4f; chi-square %.4f; smallest d %.1f"%((y.hi<.05).mean(),(y.hi<.01).mean(),(y.lo<.05).mean(),y.d.median()))
