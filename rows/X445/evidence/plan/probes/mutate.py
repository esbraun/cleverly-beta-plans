from check import *
from inspect import getsource
import replay as module
src=getsource(calc)
for c in (0,1):
    d,Q,_,_=data(3,0)
    f=fit(d,c=c,w=1)
    for g in ([1,-.99],[1,-1,.4]):
        env=vars(module).copy()
        values=[]
        for old,new in [('', ''),('C=C+l*r.residuals[0]','C=C+l*r.residuals[0]'),
            ('C,0.),ids','C,0.),np.arange(len(ids))'),('if empty else 0','if False else 0'),
            ('if empty else 0','if empty else 0')]:
            text=src.replace(old,new)
            if len(values)==1:
                text=text.replace('moves=[]','moves=[]; paid=0').replace('C=C+l*r.residuals[0]','paid+=H._cluster_credit(np.where(seen,l*r.residuals[0],0.),ids)').replace('credit=H._cluster_credit(np.where(seen,C,0.),ids)','credit=paid')
            if len(values)==3: text=text.replace('empty=np.isnan(y)','empty=np.isnan(y)\n                if empty: continue')
            exec(text,env)
            v=env['calc'](f,np.abs(g) if len(values)==4 else g,Q,d.W.values)[0]
            values.append(v)
        print(c,g,values,calc(f,g[::-1],Q,d.W.values,keys=names[:len(g)][::-1])[0])
