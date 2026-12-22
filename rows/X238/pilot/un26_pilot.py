"""6,000 fresh draws of the 26-unequal rare cell, which the earlier pilots left unsettled."""
import numpy as np, time, extend_pilot as P
from multiprocessing import Pool
P.CELLS.clear(); P.CELLS["un26rare"]=(P.BLOCK*2,.1,.6)
if __name__=="__main__":
    t=time.time(); res=[]
    with Pool(4) as pool:
        for _,o in pool.imap_unordered(P.job,[("un26rare",3*10**5+k,3*10**5+k+50) for k in range(0,6000,50)]): res+=o
    for k,n,tr in ((0,"ate",.06),(1,"ey1",.16)):
        a=np.array([x[k][:4] for x in res],float); cov=(a[:,2]<=tr)&(tr<=a[:,3])
        print("un26rare",n,"draws",len(res),"all",round(cov.mean(),4),"SEr",round((a[:,1]**2).mean()**.5/a[:,0].std(),3),"ci99",np.round(P.ci99(cov.sum(),len(cov)),4))
    print("seconds",round(time.time()-t))
