from replay import *
from replay import _mar_fit
from scipy.stats import binomtest
for m in (47,48,59,79):
    print(m,np.round(binomtest(m,80).proportion_ci(),5))
for i in range(80):
    d,Q,p,t=data(2,i)
    f=_mar_fit(d)
    b,u=Q@[1-p,p]
    x,y=[f[k].psi for k in names[:2]]
    g=[1/x,-1/y]
    a=f.contrast(lambda z:np.log(z[0]/z[1]),names[:2],gradient=lambda z:np.array(g))
    ci=compare(f,d,Q,g,a)
    truth=np.log(u/b)
    rr=np.log(f['rr'].ci)
    if ci[2,0]>truth and rr[0]<=truth<=rr[1]:
        print(i,x,y,truth,a.psi,rr,ci)
        print(d.groupby(['A','W']).Y.agg(['size','count','sum']))
        print('truth shift',truth-a.psi,'tangent',(u-x)/x-(b-y)/y)
        break
