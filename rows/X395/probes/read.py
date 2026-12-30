"""Read sample.py draws. Run from probes or pass file stems."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from laws import laws
p=Path(__file__).parent
def data(k):
    d=pd.read_csv(p/(k+'.csv'),na_values=['None'])
    n,g,b,a=laws[k.split('_')[0]]
    d['truth']=a/b
    d['hit']=(d.lo<=a/b)&(d.hi>=a/b)&(d.shown==1)
    d['sup']=(d.label=='supported')&(d.shown==1)
    return d

if __name__=='__main__':
    print('law N shown supported above below cov_supported hit_all tailwarning cpu')
    for k in sys.argv[1:]:
        d=data(k)
        s=d[d.sup]
        print(k,len(d),d.shown.sum(),len(s),(s.lo>s.truth).sum(),(s.hi<s.truth).sum(),
              round(s.hit.mean(),5),round(d.hit.mean(),5),
              d.warn.str.contains('OutcomeTail',na=False).sum(),round(d.cpu.sum(),3))
