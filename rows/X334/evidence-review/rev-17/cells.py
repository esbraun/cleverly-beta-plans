import sys
sys.path.append('plans/rows/X334/evidence')
from flag_cells import one
import numpy as np
for law in ['none_a','half_a']:
    rows=[]
    for i in range(500):
        x=one(law,17000+i)[0]
        f=x['se_built']/x['se']
        u=f<=1.3000000013
        rows.append([u,x['bare'],x['low'],x['high'],x['bare'] if u else x['built'],1 if u else f,x['label']=='supported'])
    a=np.array(rows)
    print(law,np.round(a.mean(0),5),a[a[:,0]==1,1].mean())
