from base import *
from scipy.stats import norm
z=norm.ppf(.975)
def cuts(s,d,w,g=1,b=1):
    s=np.array(s); w=np.broadcast_to(w,len(s)); u=np.repeat(np.arange(len(s)),s)
    n=len(u)/g
    v=s*w/b
    def reach(order,mass,units): return P.reach(order,mass/n,units,np.ones(len(order),bool),.05)
    row=reach(w[u]/g,w[u]/g,u)
    cl=reach(v,v,np.arange(len(s)))
    h=P.hazard_bound(len(s),.05)
    old=z*np.sqrt(h*(1-h))*np.linalg.norm(v)/n
    print("none,error,ship(zSE),row,cluster,raw",np.round([np.prod(1-np.array(d)),np.dot(s*w,d)/len(u),old,row,cl,reach(v*b/g,v*b/g,np.arange(len(s)))],7))
s=[20]*25+[1]*475
d=[.1]*25+[0]*475
cuts(s,d,1)
cuts(s,d,1,.01,.05)
cuts([100]+[26]*100,[.90]+[.012]*100,1)
cuts([50]+[26]*100,[.90]+[.012]*100,np.r_[2,np.ones(100)]*2650/2700)
print("mixed signed,absolute",abs(sum([1,-1])),sum(map(abs,[1,-1])))
exec(source("cluster").split("R,icc,d=int")[0])
for seed in range(400):
    if np.random.default_rng([seed,4]).random(1975)[1950:].min()>=.1:
        print(seed,one(seed,1,.1,True))
exec(source("cluster").split("R,icc,d=int")[0].replace(',id="site"',''))
for flag in (True,False):
    print("independent toggle",one(9,1,.1,flag))
from cleverly.inference.node_variance import NodeLoadings
for flag in (True,False):
    l=NodeLoadings(levels=("a",),loadings=np.ones((2,1,2)),times=(1,2),clustered=flag,n=2,nodes=())
    print("two singleton units",flag,l.bound(np.ones(1)))
print("conservative envelope",100*np.log(40)/2700)
