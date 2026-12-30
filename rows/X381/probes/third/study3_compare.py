"""Compare st_base.* with st_new.* in the folder argv[1].  Run in a tree that holds tests/canonical/score_assessment."""
import sys,pickle,glob,numpy as np,pandas as pd
L=lambda t:{k:v for f in glob.glob(f"{sys.argv[1]}/st_{t}.[01]") for k,v in pickle.load(open(f,"rb")).items()}
A,B=L("base"),L("new"); reg=pd.read_parquet("tests/canonical/score_assessment/property-replicates.parquet")
for g in dict.fromkeys(k[0] for k in A):
    ks=[k for k in A if k[0]==g]; bad=[k for k in ks if isinstance(A[k],str) or isinstance(B[k],str)]
    full,red=[],[];flip=lab=0
    for k in ks:
        if k in bad: continue
        (r,a),(q,b)=A[k],B[k]; m=0
        for n in a:
            x,y=a[n],b[n]; m=max(m,abs(x[0]-y[0])/x[1],abs(x[1]-y[1])/x[1]); lab+=x[4]!=y[4]
            flip+=(x[2]<=x[5]<=x[3])!=(y[2]<=y[5]<=y[3])
        (red if r or q else full).append((m,r,q))
    print(g,len(ks),"errors",len(bad),"| full span: max move in SE %.1e"%max(m[0] for m in full),"| retry:",len(red),"max %.4f"%max([m[0] for m in red] or [0]),"dropped base->new differ",sum(m[1]!=m[2] for m in red),"| cover flips",flip,"label changes",lab)
    r=reg[(reg.cell.str.startswith(g))&(reg.role=="positive")]
    if len(r):
        e=[min(abs(r[r.replicate==k[1]].estimate-a[0]).min() for a in A[k][1].values()) for k in ks if k not in bad]; print("    this tree against the committed estimates, max gap %.1e"%max(e))
