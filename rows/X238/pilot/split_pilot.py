import numpy as np, time
import extend_pilot as P
from multiprocessing import Pool
P.CELLS.clear()
B=P.BLOCK
P.CELLS.update({"un26rare":(B*2,.1,.6),"cv_un26rare":(B*2,.1,.6),"un52rare":(B*4,.1,.6),"cv_eq26rare":((42,)*26,.1,.6),"un104rare":(B*8,.1,.6)})
if __name__=="__main__":
    t=time.time(); R=dict.fromkeys(P.CELLS,1000); res={c:[] for c in R}
    with Pool(4) as pool:
        for c,o in pool.imap_unordered(P.job,[(c,10**5+k,10**5+k+50) for k in range(0,1000,50) for c in R]): res[c]+=o
    for c,o in res.items():
        J=len(P.CELLS[c][0])
        for k,n,tr in ((0,"ate",.06),(1,"ey1",.16)):
            b=np.array([x[k][4] for x in o]); cov=np.array([x[k][2]<=tr<=x[k][3] for x in o]); low=b<J*.1
            print(c,n,"all",round(cov.mean(),3),"fewer",round(low.mean(),2),np.round((cov[low].mean(),*P.ci99(cov[low].sum(),low.sum())),3),"rest",np.round((cov[~low].mean(),*P.ci99(cov[~low].sum(),(~low).sum())),3))
    print(round(time.time()-t))
