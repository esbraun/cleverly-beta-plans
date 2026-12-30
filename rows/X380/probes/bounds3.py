"""Quadratic-form witnesses independent of the fitted root."""
import numpy as np
from guard import fraction,K
rng=np.random.default_rng(380)
I=np.eye(2)
# No coordinate violates K F + T. The sum does.
B=3*np.ones((2,2))
assert np.all(np.diag(B-K*I-I)<0)
a=fraction(B,I,I)
print('sum',a,1/(6-K))
assert abs(a-1/(6-K))<1.e-12
assert fraction((K+1-1.e-7)*I,I,I)==1
assert fraction((K+1+1.e-7)*I,I,I)<1
assert fraction(0*I,0*I,0*I)==1
assert fraction(I,I*0,I*0)<2.e-12
print('singular',fraction(I,I*0,np.diag([0.,1.])))
worst=0
for p in (1,2,8):
    for _ in range(200):
        X,Y,Z=rng.normal(size=(3,13,p))
        Y*=2
        b,f,t=[x.T@x for x in (Y,X,Z)]
        a=fraction(b,f,t)
        final=a*Y+(1-a)*np.sqrt(K)*X
        assert np.linalg.eigvalsh(final.T@final-K*f-t)[-1]<1.e-9
        R=np.linalg.qr(rng.normal(size=(p,p)))[0]@np.diag(np.geomspace(.0001,1000,p))
        other=fraction(*[R.T@m@R for m in (b,f,t)])
        worst=max(worst,abs(a-other))
print('600 bases max absolute change',worst)
# A limit of numerical recoding invariance when the metric loses rank.
D=np.diag([1.,6.])
for e in [1.e-4,1.e-7]:
    R=np.array([[1.,1.],[0.,e]])
    print(e,fraction(D,I,I),fraction(*[R.T@m@R for m in (D,I,I)]))
