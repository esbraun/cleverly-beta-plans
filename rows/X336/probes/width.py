import sys,pickle; sys.path.insert(0,"/tmp/x336")
from pilot import *
out={}
for cell in ("proj_JKn","proj_JKn_dense","proj_BRR","msm_boot","ltmle_JKn"):
    for s in range(12 if cell!="ltmle_JKn" else 6):
        e,_=fit(cell,900000+s)
        for k,v in e.items():
            if "[" in k: out[cell,s,k]=(v.variance**.5,v.reference_df)
pickle.dump(out,open(sys.argv[1],"wb"))
