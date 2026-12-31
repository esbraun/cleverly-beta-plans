"""Row order: linear pair whose noise is a few roundings; 40 orders. spread of the outcome of the rule by size of the noise."""
from lib import *
from collections import Counter
h,a,b,r=balanced(80); s=-.5*h; y=.5+.15*(2*a-1)*b+.05*r
for delta in (5e-16,1e-15,1.7e-15,3e-15,3.4e-15,4e-15):
    z=s+1e-7*h+delta*b*(r>0); d=pd.DataFrame(dict(S=s,Z=z,A=a,Y=y,W=b,psu=np.arange(len(y))//16))
    c=Counter(); est=[]
    for seed in range(12):
        o=read(d.sample(frac=1,random_state=seed).reset_index(drop=True),cluster='psu',q_bounds=(0.,1.)); c[o[0]]+=1
        if o[0]!='refused': est.append(o[1:3])
    e=np.array(est); print(TREE,delta,dict(c),'estimates %.12e..%.12e se max %.1e'%(e[:,0].min(),e[:,0].max(),e[:,1].max()) if est else '')
# a decent-sized pair, where the noise is far from the rounding limit, in 12 orders
for name,z in (('-S',-s),('-S+1e-11 b',-s+1e-11*b),('S+1e-6 h',s+1e-6*h)):
    d=pd.DataFrame(dict(S=s,Z=z,A=a,Y=y,W=b,psu=np.arange(len(y))//16)); c=Counter()
    for scale in SCALES:
        for seed in range(6): c[scale,read(d.sample(frac=1,random_state=seed).reset_index(drop=True),scale,cluster='psu',q_bounds=(0.,1.))[0]]+=1
    print(TREE,name,dict(c))
