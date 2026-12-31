import types
r=types.ModuleType('reach')
exec(open('scratch/reach.py').read().split('T=table')[0],dict0:=r.__dict__ | {'__file__':'scratch/reach.py'})
import numpy as np
from scipy.special import ndtr
from scipy.stats import poisson
def worst(m,d,q,grid=np.linspace(0,1,21)):
    if not m: return ndtr(d*(1-q)-1.959964)+ndtr(-d*(1-q)-1.959964),1
    a,b=np.indices((int(m+9*np.sqrt(m)+12),)*2)
    x=d*((grid[:,None,None]-q)-(a*(1-q)-b*q)/m)
    z=1.959964*np.sqrt(1+(d/m)**2*(a*(1-q)**2+b*q*q))
    if m not in cache: cache[m]=poisson.pmf(a,m*grid[:,None,None])*poisson.pmf(b,m*(1-grid[:,None,None]))
    u=(cache[m]*(ndtr(x-z)+ndtr(-x-z))).sum((1,2))
    return u.max(),grid[u.argmax()]
cache={}
dict0['worst']=worst
r.__dict__.update(dict0)
np.save('scratch/dstar.npy',np.array([[r.solve(m,q) for q in r.QS] for m in r.MS]))
