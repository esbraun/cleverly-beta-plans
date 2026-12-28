"""The two limits of the top group hit exactly: score levels 10, 5, -1 (gap ratio .5) and 3, 1, -1 (half of the side), two arms, 200 row orders and four units."""
import sys;sys.path.insert(0,"../probes");import sim,numpy as np
for name,m,c in(('gap',(10,5,-1),(10,20,200)),('half',(3,1,-1),(10,30,60))):
    x=np.repeat(m,c).astype(float); y=(np.arange(len(x))%4==0)*1.;y[:c[0]]=0;x=np.tile(x,2);y=np.tile(y,2);a=np.repeat([1.,-1],len(x)//2);o=[]
    for s in range(200):
        r=np.random.default_rng(s);i=r.permutation(len(x));v=(x[i]+1)*r.choice([.1,.03,1,7]);v=(v-v.mean())*a[i];o.append(sim.one(v,v,np.zeros(len(v)),y[i],.2,.9)[:,0].sum()>0)
    print(name,sum(o),'of 200 find the group')
