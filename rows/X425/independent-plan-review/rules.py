# Usage: ROWS=<plans>/rows rules.py LAW FIRST STOP. X399 rev 4 against four shorter rules, one CSV of fits.
import os,sys,inspect,warnings; P=os.environ["ROWS"]; sys.path[:0]=[P+"/X425/probes",P+"/X399/probes",P+"/X424/independent-plan-review",P+"/X399/independent-plan-review"]
import four, screen as s, pandas as pd, numpy as np
def arm():
    src=inspect.getsource(four.new).replace('    assert total+1e-10>=x._contrast.exact','').replace('H._reach(*args)/W,','')
    src=src.replace('            def parts','''            S=q*np.cumsum((h*k)[at])[end]
            best=max(best,np.minimum(S,(h*(1-P)).sum()+q*(h*P).sum()).max()/W)
            def parts''')
    ns=dict(vars(four)); exec(src,ns); return ns['new']
def empty():
    src=inspect.getsource(four.new).replace('    assert total+1e-10>=x._contrast.exact','').replace('H._reach(*args)/W,','')
    src=src.replace('            def parts','''            S=q*np.cumsum((h*k)[at])[end]
            best=max(best,np.where(np.isnan(seen),0,S).max()/W)
            def parts''')
    ns=dict(vars(four)); exec(src,ns); return ns['new']
s.c.L['multi_logit']=dict(s.c.L['multi'],tree=False); s.c.SEED['multi_logit']=191
R=[('finite',s.variant('finite')),('cap',s.variant('cap')),('empty',empty()),('arm',arm())]
name,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); d=[]
for i in range(a,b):
    try: d.extend(s.trial(name,i,R))
    except Exception as e: print("err",i,repr(e)[:100])
pd.DataFrame(d).to_csv(f"x425-{name}-{a}.csv",index=False)
