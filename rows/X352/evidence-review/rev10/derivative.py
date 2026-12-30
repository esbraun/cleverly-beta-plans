import sys
sys.path.insert(0,'plans/rows/X352/evidence')
from ratio_hidden import observed_mean
import numpy as np
from cleverly.sensitivity._tilt_targeting import residual_block,tilted_regression
r=np.random.default_rng(35210)
q=r.uniform(.002,.998,(500,2));p=r.uniform(.03,.99,q.shape)
g=r.uniform(-4,4,q.shape);y=r.integers(2,size=len(q));R=r.integers(2,size=len(q)).astype(bool)
m=lambda x,j:tilted_regression(x,j,g)
eps=1e-6
dq=(m(q+eps,p)-m(q-eps,p))/(2*eps)
dp=(m(q,p+eps)-m(q,p-eps))/(2*eps)
k=p+(1-p)*np.exp(g)/(1+np.expm1(g)*q)**2
u=dq*R[:,None]*(y[:,None]-q)/p+dp*(R[:,None]-p)
print('kappa,block max',abs(k-dq).max(),abs(u-residual_block(y,R,q,p,g)).max())
n=10
G=np.tile([.8,.2],(n,1));P=np.full_like(G,.5)
for b,c in [(-1,1),(-4,3.2)]:
    T=lambda x:observed_mean(np.zeros(n,int),np.arange(n)==0,np.ones(n),0,G,G*P,G*P,P,np.full(n,.8),np.full(n,x),P,b,c)
    print('two,one,credit difference',T(.6),T(.8),T(.8)-T(.6))
