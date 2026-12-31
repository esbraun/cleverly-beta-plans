import pickle,sys,numpy as np,glob
for f in sys.argv[1:]:
    for (name,n,P),(b0,r) in pickle.load(open(f,"rb")).items():
        ok=[x for x in r if not any(isinstance(z,str) for z in x.values())]
        if not ok:continue
        for c in(0,1):
            a=np.array([[x[m][c][1] for m in("base","blend","truth","ipw")] for x in ok]);s=~np.isnan(a)
            log=np.array([x["blend"][-1][1:] for x in ok]);il=np.array([x["ipw"][-1][1:] for x in ok])
            psi=np.array([x["base"][c][0] for x in ok])
            sd=psi.std()
            print(name,n,"PA"[1-P],c,"shown",s[:,0].sum(),"lost",(s[:,0]&~s[:,1]).sum(),"gain",(~s[:,0]&s[:,1]).sum(),"truth-lost",(s[:,0]&~s[:,2]).sum(),"gain",(~s[:,0]&s[:,2]).sum(),"sd %.3f"%sd,"se/sd base %.2f blend %.2f truth %.2f"%tuple(np.nanmean(a[:,:3],0)/sd),"m<.3",(log[:,0]<.3).sum(),"ipw<f",(il[:,2]<1).sum(),"max se ratio blend/truth %.2f min %.2f"%(np.nanmax(a[:,1]/a[:,2]),np.nanmin(a[:,1]/a[:,2])))
tot=dict(fits=0,k=0,shown=0,lost=0,gain=0,tl=0,tg=0)
for f in sys.argv[1:]:
    for K,(b0,r) in pickle.load(open(f,"rb")).items():
        for x in r:
            if any(isinstance(z,str) for z in x.values()):continue
            tot["fits"]+=1;tot["k"]+=x["blend"][-1][3]<1
            for c in(0,1):
                b,p,t=[x[m][c][1]==x[m][c][1] for m in("base","blend","truth")]
                tot["shown"]+=b;tot["lost"]+=b and not p;tot["gain"]+=p and not b;tot["tl"]+=b and not t;tot["tg"]+=t and not b
print(tot)
