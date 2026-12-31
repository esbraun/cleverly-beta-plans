from base import *
from cleverly.targets import TARGETS
print(list(TARGETS))
for V,m in [(5,1),(10,1),(20,1),(50,1),(5,2),(5,5),(5,10),(10,5),(10,10),(5,60)]:
 for pad in ([False,True] if m==1 else [False]):
    z=d.copy() if pad else d.iloc[:V*m].copy()
    if pad:
        z.w=0.
        for i,(_,j) in enumerate(random_partition(n,V,seed=0)):
            z.loc[j[0],'w']=1.
            z.loc[j[0],'y']=i%5+1.
    for cv in (True,False):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:
                b=fit(z,t="ey_obs",cv_evaluation=cv,n_folds=V,g_bounds=(.05,.95)).single()
                v=b.estimates['ey_obs']
                print(V,m,pad,cv,v.psi,v.std_error,v.ci,v.inference,v.support.label)
            except Exception as e:
                print(V,m,pad,cv,type(e).__name__,str(e)[:100])
                if V==20 and cv and not pad:
                    import traceback
                    traceback.print_exc()
            if caught:print(len(caught),set(str(w.message)[:110] for w in caught))
