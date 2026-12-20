"""An unused column should be ignored or explicitly refused by name."""
import numpy as np, pandas as pd, cleverly as cl, traceback
g = np.random.default_rng(669)
f = pd.DataFrame(dict(x=g.normal(size=100),a=g.integers(2,size=100),y=g.integers(2,size=100)))
for k in ('unused',1):
    try:
        s=cl.CausalStudy(f.assign(extra=1).rename(columns={'extra':k}),
            design=cl.PointTreatment(outcome='y',treatment='a',adjustment=('x',)))
        print(k,'accepted')
    except Exception as e:
        print(k,type(e).__name__,str(e)[:160])
        for frame in traceback.extract_tb(e.__traceback__):
            if 'cleverly' in frame.filename:
                print(frame.filename.split('cleverly')[-1],frame.lineno,frame.line)
