import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd, time
from joblib import Parallel, delayed
import pt
if __name__=='__main__':
    t0=time.time()
    R=Parallel(4)(delayed(pt.one)(k,l,s) for k in sys.argv[2].split(',') for l in sys.argv[3].split(',') for s in range(int(sys.argv[1])))
    t=pd.DataFrame(R); 
    if 'err' in t: print(t.err.value_counts())
    t=t[t.shown.notna()]
    def g(d):
        q=lambda m:f"{int(m.sum())}:{d['cov'][m].mean():.3f}" if m.any() else '0'
        sh=d.shown.astype(bool); w=(d.s>.1)|(d.e<.5)
        return pd.Series(dict(shown=q(sh),s10=q(sh&(d.s>.1)),e=q(sh&(d.e<.5)),kept=q(sh&~w),withheld_new=q(sh&w),now_with=q(~sh),relaxed=q(~sh&~w)))
    print(t.groupby(['kind','law']).apply(g,include_groups=False).to_string(),time.time()-t0)
