import sys; sys.path.insert(0,"rows/X342/pilot/review")
from hardlib import *
if __name__=="__main__":
    R=int(sys.argv[1])
    for c in sys.argv[2:] or CELLS:
        t=time.time(); o=Parallel(int(__import__('os').environ.get('NP','2')))(delayed(one)(c,s) for s in range(10000,10000+R)); ok=[v for v in o if v]
        if len(ok)<R/2: print(c,"kept",len(ok)); continue
        x=np.array([v[1] for v in ok],float)
        print(c,"kept",len(ok),"tries",round(np.mean([v[0] for v in ok]),2),"sec",round(time.time()-t))
        for i,q in enumerate(("ate","ey1","ey0","rr","or")):
            y=x[:,i]; g=y[:,3]>0; print("  %-4s all cov %.4f ratio %.3f | supported %.3f: cov %.4f ratio %.3f bias/sd %.2f"%(q,y[:,0].mean(),y[:,2].mean()/y[:,1].std(ddof=1),g.mean(),y[g,0].mean(),y[g,2].mean()/y[g,1].std(ddof=1),y[g,1].mean()/y[g,1].std()),flush=True)
