"""Reads the files of sel.py: coverage by what the rule did, for an error of k outcome SDs in the empty history."""
import glob,numpy as np
S=np.sqrt(.5925); K={"skew":(.137,.1,S,0),"normal":(.137,.1,S,0),"binary":(.137,.1,np.sqrt(.21),.3),"rare":(.07,.036,np.sqrt(.0384),.04),"even":(.07,.036,np.sqrt(.21),.3),"skewd":(.043,.043,S,0)}
for law,(h,l,sd,base) in K.items():
    d=np.concatenate([np.load(f) for f in sorted(glob.glob(f"sel_{law}_*.npy"))]).reshape(-1,3,6); print(law,len(d))
    for i,(nm,late,b0) in enumerate((("contrast",(h-l)/2,0.),("mean hi",h/2,base),("mean lo",l/2,base))):
        if law=="skewd" and i!=1: continue
        psi,se,b,old,lo,hi=d[:,i].T; B,O=b/se,old/se; g={"all":B>=0}
        g.update({"newly shown":(B<.5)&(O>=.5),"withheld":B>=.5} if i==0 else {"shown":B<.5,"withheld":B>=.5})
        print("  %s: corr(psi, se) %.2f, median B %.2f, median B of rev 9 %.2f"%(nm,np.corrcoef(psi,se)[0,1],np.median(B),np.median(O)))
        for k in (-1,-.3,0,.3,1):
            t=b0+late*k*sd; print("    k %4.1f  "%k+"; ".join("%s %s of %d"%(q,"%.3f"%((lo<=t)&(t<=hi))[m].mean() if m.any() else "-",m.sum()) for q,m in g.items()))
