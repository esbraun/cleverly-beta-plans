import numpy as np,glob
for f in sorted(glob.glob('/root/scratch/xclip/h5_*.txt')):
    L=[l.split() for l in open(f)]
    if not L: print(f,"empty"); continue
    Z=np.array([[float(x) for x in l[4:]] for l in L]); print(f[-8:],L[0][:3],"draws",len(Z)); R=np.any([(Z[:,k:k+2]>.5).any(1) for k in(0,3)],0)
    for k,nm in ((0,"now"),(3,"log rule")):
        run=(Z[:,k:k+2]>.5).any(1); d=(Z[:,k]-Z[:,k+1])[~R]; print("  ",nm,"runaway",run.sum(),"converged",Z[:,k+2].mean().round(2),"both",int((run&(Z[:,k+2]>0)).sum()),"sd",d.std().round(4),"mean",d.mean().round(4))
