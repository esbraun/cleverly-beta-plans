import numpy as np
from scipy.special import stdtrit
r=np.random.default_rng(61073)
for m,F,h in [(1,5,0),(1,20,0),(2,2,3),(2,4,1),(3,3,2),(30,4,1)]:
    k=2*m*F; n=k+2*m*h
    for rare in range(1+(m==2)):
        total=np.zeros(5)
        for j in range(100):
            u=r.uniform(-3**.5,3**.5,(200,F,m,2))
            if rare:
                u=(2.5*((r.random(u.shape)<.2)-.2)*[1,-1]+.03*u)/np.sqrt(1.0009)
            b=u.mean(2)
            d=b[:,:,1]-b[:,:,0]
            e=d.mean(1)
            x=np.broadcast_to(((d-e[:,None])/np.sqrt(1-1/k))[:,:,None,None],u.shape)
            if m>1: x=x+2*(u-b[:,:,None,:])*[-1,1]/np.sqrt(1-1/m)
            x=x.reshape(200,k)
            s=(x*x).sum(1)
            df=np.maximum(5,2*s*s/((x*x-s[:,None]/k)**2).sum(1))
            if k<40: df=np.minimum(k-1,df)
            q=stdtrit(df,.975)
            a=(x**3).sum(1)/(6*s**1.5)
            t=q+np.maximum(0,-np.sign(e)*a*(2*1.959964**2+1))
            v=s*n/((n-1)*k*k)
            oracle=4/k
            paired=stdtrit(F-1,.975)*d.std(1,ddof=1)/np.sqrt(F)
            total+=[sum(v/oracle),sum(abs(e)<=t*np.sqrt(v)),
                    sum(abs(e)<=t*np.sqrt(oracle)),sum(abs(e)<=paired),sum(df)]
        print(m,F,rare,np.round(total/20000,5))
