import sys, numpy as np
sys.argv=[sys.argv[0]]
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/Fix-18/s1')
import s1
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold
for law in ["O","K","J","L","P","B","G","M"]:
    for n in (2000,8000):
        qs=[]
        for rep in range(1000,1008):
            a,h,ratio=s1.LAWS[law](n,rep); pa=s1.probe.policy(a); r,rp=ratio(a),ratio(pa)
            rng=np.random.default_rng(7_000_000+rep); s=s1.residual_variance(a,h); t=s*rng.chisquare(1,size=n)
            so,sp=np.zeros(n),np.zeros(n)
            for tr,te in KFold(5,shuffle=True,random_state=rep).split(a):
                m=HistGradientBoostingRegressor(max_depth=5,random_state=0).fit(np.column_stack([a[tr],h[tr]]),t[tr])
                so[te]=np.maximum(m.predict(np.column_stack([a[te],h[te]])),0); sp[te]=np.maximum(m.predict(np.column_stack([pa[te],h[te]])),0)
            top=r>=np.quantile(r,.95)
            d=s1.readings(r,rp,r,s,t,so,sp,top); qs.append((d['q_plugin'],d['q_one_step'],r.max()))
        q=np.array(qs); print(law,n,"plug %.2f±%.2f one %.2f±%.2f rmax %.0f"%(q[:,0].mean(),q[:,0].std(),q[:,1].mean(),q[:,1].std(),q[:,2].max()),flush=True)
