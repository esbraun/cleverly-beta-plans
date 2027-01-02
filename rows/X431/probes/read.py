import sys
import numpy as np
from scipy.special import logit
from scipy.stats import norm

rows = [line.split() for file in sys.argv[1:] for line in open(file) if line[0].isdigit()]
for h in [3,1,2]:
    a = np.array([r for r in rows if int(r[1])==h],float)
    if not len(a):
        continue
    assert len(set(a[:,0]))==len(a)
    p,se,d = a[:,2:5].T
    z = norm.isf(.025)
    truth = .85*(1-.9**h)+.15*(1-.75**h)
    bias = .15*.75**h
    def need(x):
        return abs(logit(x)-logit(truth))*x*(1-x)/z
    assert np.array_equal(need(p)<=se,a[:,5])
    b = a[:,13:].reshape(len(a),h,7)
    m,y,flat,paid,fitted,true,delta = b.transpose(2,0,1)
    assert np.all(y[:,-1]==m[:,-1])
    shifts = delta*np.cumprod(np.c_[.75*np.ones(len(a)),(1-y/m)[:,:-1]]/.75,axis=1)*.75**np.arange(h-1,-1,-1)
    assert np.allclose(shifts.sum(1),bias,atol=1e-12)
    print("visit,n,hits ordinary,D,oracleV,oracleV+D,oracleCenter",h,len(a),
          a[:,5:13:2].sum(0),sum(need(p-bias)<=se))
    base = np.sqrt(np.maximum(0,se**2-paid[:,-1]))
    print("replace final with D",sum(need(p)<=base+d/z))
    print("widths",a[:,6:13:2].mean(0),"error",np.mean(p-truth),np.std(p-truth))
    print("flat,full,paid,flat fit-truth,flat true,true all,shift")
    print(np.c_[flat.sum(0),(y==m).sum(0),paid.mean(0),(flat*fitted).mean(0),
                (flat*true).mean(0),true.mean(0),shifts.mean(0)])
    for j in np.argsort(need(p)-se-d/z)[-2:]:
        print("stress",int(a[j,0]),p[j],se[j],d[j],need(p[j]),b[j,:,:2].T)
