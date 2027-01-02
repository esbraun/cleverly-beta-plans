from check import *
from scipy.stats import binom
for j in (0,2,3):
    start=process_time()
    rows=[]
    for i in range(501,531):
        d,Q,p,t=data(j,i)
        b,u=Q@[1-p,p]
        row=[]
        for multi in (False,True):
            if multi:
                d.loc[(d.A==0)&(d.index%2==0),'A']=2
            f=fit(d,targets=('ey',) if multi else names[:2])
            keys=['ey[1.0]','ey[0.0]','ey[2.0]'] if multi else names[:2]
            for g in ([[1,-.5,-.5]] if multi else [[.5,.5],[1,-.99]]):
                truth=g[0]*u+sum(g[1:])*b
                for rule in (R._missing_contrast,replay):
                    with patch.object(R,'_missing_contrast',rule):
                        a=f.contrast(lambda x:x@g,keys,gradient=lambda x:np.array(g))
                        row.append(int(a.ci[0]<=truth<=a.ci[1]))
        rows.append(row)
    print(j,np.sum(rows,0),process_time()-start,flush=True)
