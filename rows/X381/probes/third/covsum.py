"""Summary of coverage3.py, in the folder where it ran.  Units 1e-12, 1e-2, 1, 10, 1e12."""
import glob,numpy as np
for q,g in (("fitted","fitted"),("wrong","known"),("wrong","fitted")):
    for n in (1000,4000):
        x=np.concatenate([np.load(f) for f in glob.glob(f"cov_{q}_{g}_{n}_*.npy")]); b,s=x[...,0],x[...,1]; sd=b[:,2].std()
        print(q,g,n,len(x),"| bias/SD",(b.mean(0)/sd).round(3),"| cover",(abs(b)<1.959964*s).mean(0).round(4),"| SE/SD",(s.mean(0)/b.std(0)).round(3),"| gap/SD",(np.sqrt(((b-b[:,2:3])**2).mean(0))/sd).round(4))
