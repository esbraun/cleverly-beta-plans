import pickle,glob,numpy as np,sys
sys.path[:0]=["/tmp/r/p","."]; import hard,oracle as O
for i in (0,1):
    o=[r for f in glob.glob(f"/tmp/r/out/d{i}-*") for r in pickle.load(open(f,"rb"))]
    if not o: continue
    psi,s,h,se,a=[np.array([r[j] for r in o]) for j in range(5)]; e=np.abs(psi-O.truth(hard.CASES[i])); crit=np.where(s,h/se[:,0],0); own=(a<1)[:,None]&s&(se[:,0]**2<=3.4142*se[:,1]**2+se[:,4]**2)
    print(hard.CASES[i][1],"fits",len(o))
    for k,n in ((0,"main"),(1,"first"),(2,"one weight"),(3,"by direction")):
        q=np.where(s,se[:,k]/np.median(se[:,k],0),0); c=((e<=crit*se[:,k])&s).sum(0)/s.sum(0); base=c if k==0 else base
        print("  ",n,">10",(q>10).sum(),"max",q.max().round(1),"cov",c.round(4),"min change",(c-base).min().round(4),"mean SE/SD",[round(se[s[:,j],k,j].mean()/psi[s[:,j],j].std(),2) for j in range(s.shape[1])],"not oversized: SE/main median",np.median((se[:,k]/se[:,0])[own]).round(2))
