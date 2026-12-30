import sys,numpy as np; sys.path.insert(0,"/home/user/runs/rev"); from own import *
from cleverly.estimators import targeting as T; import variant
S=[]; o=T.solve_bounded_mechanism; sp=T.span_basis; SP=[]
def cap(a,raw,basis,w,**k): f=o(a,raw,basis,w,**k); S.append((a,raw,basis,k["bounds"],f)); return f
T.solve_bounded_mechanism=cap
def sc(h,w,z):
    s=np.sqrt((h**2).mean(0)); SP.append(np.linalg.svd(h/np.where(s>0,s,1),compute_uv=False)); return sp(h,w,z)
T.span_basis=sc
if sys.argv[4:]==["v"]: variant.on()
for law in sys.argv[1].split(","):
    n=int(sys.argv[2]); tab={}
    for s in range(int(sys.argv[3])):
        S.clear(); SP.clear(); r=lib(draw(law,n,s),"estimated"); a,raw,X,(lo,hi),f=S[0]; out=(raw<lo)|(raw>hi)
        share=[float((X[out]@v)@(X[out]@v)/max((X@v)@(X@v),1e-300)) for v in np.linalg.svd(X[out],full_matrices=False)[2]][:1] if out.any() else [0]
        c=r.fluctuations["effect_modification"].reduction.converged; k=(bool(out.any()),X.shape[1]); t=tab.setdefault(k,[0,0,[]]); t[0]+=1; t[1]+=c; t[2].append(share[0])
        if s<3: print("  ",law,s,"sv/max",np.array2string(SP[0]/SP[0][0],precision=1),"rows out",out.sum(),"largest share of a direction on them %.3f"%share[0],"treated share there",a[out].mean() if out.any() else None,c, sorted({e.support.label for e in r.estimates.values()}))
    for k,t in sorted(tab.items()): print(law,n,sys.argv[4:],"rows outside bounds",k[0],"columns",k[1],"fits",t[0],"converged",t[1],"median share %.3f"%np.median(t[2]))
