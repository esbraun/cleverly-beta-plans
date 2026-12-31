"""Conditional, independent binomials. No leverage, censored or lost fits."""
from itertools import product
import numpy as np
import pandas as pd
from scipy.stats import binom,t,norm
from pathlib import Path
z=norm.ppf(.975)
def grid(m,n,a,b):
    def arm(m,a):
        k=np.arange(1,m)
        w=binom.pmf(k,m,a)
        return k[w>1e-13]/m,w[w>1e-13]
    x,u=arm(m,a)
    y,v=arm(n,b)
    x=x[:,None]
    w=np.outer(u,v)
    w=w/w.sum()
    def moment(m,x,j):
        return m*(x*((1-x)/(m*x))**j+(1-x)*(-1/m)**j)
    s1,s0=moment(m,x,2),moment(n,y,2)
    s=np.sqrt(s1+s0)
    acc=(moment(m,x,3)-moment(n,y,3))/(6*s**3)
    df=2/np.maximum(1e-14,(moment(m,x,4)+moment(n,y,4))/s**4-1/(m+n))
    q=t.ppf(.975,np.maximum(df,5))
    bias=acc*(2*z*z+1)
    e=np.log(x/y)-np.log(a/b)
    old=abs(e)<=z*s
    full=(e<=(q+np.maximum(-bias,0))*s)&(-e<=(q+np.maximum(bias,0))*s)
    def score(h):
        return (w*(old|(h&full))).sum(), (w*(1+h*((q+abs(bias)/2)/z-1))).sum()
    return [m,n,a,b,(w*old).sum(),*score(True),*score(acc*(s1-s0)<0),*score(abs(acc)>s),*score(6*abs(acc)>s),*score(3*abs(acc)>s),*score(2*abs(acc)>s)]
if __name__=='__main__':
    rows=[]
    for (m,n),a,b in product([(25,475),(40,3960),(50,4000),(80,7920),(100,900),(100,7900),
                               (200,800),(250,250),(400,3600),(500,500)],
                              [.05,.1,.2,.5,.7,.8,.83,.85,.875,.9,.93,.95,.96,.97,.98,.99],[.05,.2,.5,.8,.9,.95,.98,.99]):
        if min(m*min(a,1-a),n*min(b,1-b))>=5-1e-9:
            rows.append(grid(m,n,a,b))
    d=pd.DataFrame(rows,columns='m n a b old full lf sign ls select lt one l1 two l2 three l3'.split())
    d.to_csv(Path(__file__).with_suffix('.csv'),index=False,lineterminator='\n')
    for k in [d[['a','b']].max(axis=1)<=.8,d[['a','b']].max(axis=1)>=.9]:
        e=d[k]
        print(len(e),e[['old','full','sign','select','one','two','three']].min(),e[['lf','ls','lt','l1','l2','l3']].mean())
        print(e.nsmallest(4,'three').to_string(index=False))
