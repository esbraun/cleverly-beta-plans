import numpy as np
from cleverly.estimators.reduced import ReducedSet
from cleverly.fluctuation.reduced import reduced_outcome_submodel
rng=np.random.default_rng(359)
n=900;a=np.repeat([0.,1.,2.],300);v=rng.normal(size=n)
x=np.c_[np.ones(n),v]
y=.5+.2*(a==2)+.03*rng.normal(size=n)
gr1=np.ones((n,3))/3
gr2=gr1[:,:,None]*np.stack([v**2,1+v],1)[:,None,:]
obj=ReducedSet(0*gr2,gr1,gr2,(0.,1.,2.),(.01,.99))
h=reduced_outcome_submodel(a,obj,bounds=obj.g_bounds).observed
H=np.column_stack([x*((a==1)*3.-(a==0)*3.)[:,None],h])
for keep in [[0,1,2,3,5,6],list(range(8))]:
    z=H[:,keep];e=np.linalg.lstsq(z,y-.5,rcond=None)[0]
    err=y-.5-z@e
    print(len(e),H.T@err/n,e[:2])
z=np.tile([-1.,1.],n//2)
H=np.ones((n,8));H[:,-1]+=2e-9*z
u,s,v=np.linalg.svd(H,full_matrices=False)
res=z-u[:,0]*(u[:,0]@z)
print('relative sv, max score, RMS',s[1]/s[0],max(abs(H.T@res/n)),np.sqrt(res@res/n))
