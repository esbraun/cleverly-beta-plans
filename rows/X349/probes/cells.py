"""Stratified trial. Enumerate the random outcomes, conditional on allocation."""
from oracle import *
from scipy.stats import binom

def data(k,j,m,n,low,high):
    def fill(f,r):
        rows=[]
        for b,c,size in [(0,0,n),(0,1,20),(1,0,20),(1,1,m)]:
            for a,d in [(0,0),(0,1),(1,0),(1,1)]:
                x=np.arange(size)
                y=np.where(x%2,.45,.55)
                if (a,d)==(0,0):
                    if (b,c)==(0,0): y=np.where(x<k,low,high)
                    if (b,c)==(1,1): y=np.where(x<j,.01,.99)
                rows.extend(zip(*[np.full(size,z) for z in (b,c,a,d)],y))
        f.loc[:,:]=np.asarray(rows)
    return fill

def check(k,j,m=8,n=100,w=.074,low=.02,high=.98,base=True,**kw):
    a=np.kron([1.,w,w,w],[1.,0.])
    opts=dict(n=4*(n+40+m),modify=data(k,j,m,n,low,high),q_bounds=(0,1))|kw
    e=read(trial(349,**opts),a)
    old=read(fit(349,**opts),a) if base else None
    return old,e

if __name__=='__main__':
    warnings.simplefilter('ignore')
    for k in [40,43,45,50,55,56,60,62,64,65]:
        old,e=check(k,8)
        print(k,old.inference,e.psi,ci(e),e.inference,e.plugin_std_error,
              [(t.silent_share,t.deciding_df) for t in e.deciding])
