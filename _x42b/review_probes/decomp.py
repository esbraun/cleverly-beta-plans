import numpy as np, itertools
from scipy.stats import norm, qmc
from scipy.special import expit
SD=1.5; WB=2.5
lo=lambda l: 4+2*l; hi=lambda l: 8+2*l; ce=lambda l: 6+2*l
def tn_ppf(u, m, a, b):
    A=norm.cdf((a-m)/SD); B=norm.cdf((b-m)/SD); return m+SD*norm.ppf(A+u*(B-A))
up=lambda a,l: np.where(a<hi(l)/1.12, 1.12*a, a)
down=lambda a,l: np.where(a<lo(l)/0.85, a, 0.85*a)
ident=lambda a,l: a
def value(d, U, L_assigned=True, A_assigned=True):
    w=norm.ppf(norm.cdf(-WB)+U[:,0]*(norm.cdf(WB)-norm.cdf(-WB)))
    ey=np.zeros(len(w))
    for path in itertools.product((0.,1.),repeat=3):
        wt=np.ones(len(w)); gd=np.zeros(len(w)); gn=np.zeros(len(w)); lprev=0.; lag=np.zeros(len(w))
        for t,l in enumerate(path):
            p=expit(0.3+0.6*w-0.35*(gd if L_assigned else gn)+0.8*lprev); wt=wt*(p if l else 1-p)
            m=ce(l)+0.3*(gd if A_assigned else gn)+0.3*w
            an=tn_ppf(U[:,t+1], m, lo(l), hi(l)); ad=d(an,l)
            g=ad-ce(l)
            if t<2: lag=lag+g
            gd=g; gn=an-ce(l); lprev=l
        ey+=wt*expit(0.5-0.45*gd+0.9*lprev+0.3*w-0.1*lag)
    return ey.mean()
U=qmc.Sobol(4, scramble=True, seed=5).random_base2(18)
nat=value(ident,U)
for name,d in (("up",up),("down",down)):
    print(name, "truth %.4f"%(value(d,U)-nat),
      "L natural, engine carries assigned %.4f"%(value(d,U,False,True)-nat),
      "L responds, engine natural %.4f"%(value(d,U,True,False)-nat),
      "both natural (adjust-regression estimand) %.4f"%(value(d,U,False,False)-nat))
