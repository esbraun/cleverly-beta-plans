from scipy.stats import norm
import numpy as np
# per-label SE-ratio pass model calibrated to guide/studies.md (0.95 at R=2400): s=c/sqrt(R)
c=0.07/(1.96+2.576)*np.sqrt(2400)
def p(R,ratio=1.0):
    s=c/np.sqrt(R); h=2.576*s
    return norm.cdf((1.07-h-ratio)/s)-norm.cdf((0.93+h-ratio)/s)
for R in (2400,4000,8000,13200):
    print(R,'label %.3f'%p(R),'family9 %.3f'%p(R)**9,'label@0.971 %.3f'%p(R,0.971),'family9@0.971 %.3f'%p(R,0.971)**9)
