import pickle,glob,numpy as np,sys
sys.path[:0]=["/tmp/r/p"]; import blip
o=sum((pickle.load(open(f,"rb")) for f in sorted(glob.glob("/tmp/r/out/b5-*"))),[]); bad=[r for r in o if len(r)==2]; ok=[r for r in o if len(r)==3]
f=lambda j,i:np.array([[e[i] for e in r[j][0]] for r in ok]); names=[e[0] for e in ok[0][1][0]]; tr=np.array([blip.T[n] for n in names]); a=np.array([min(c[4] for c in r[1][1]) for r in ok])
print("draws",len(o),"fits",len(ok),"active",(a<1).sum())
psi=f(1,1)
for j,n in ((1,"main"),(2,"guard")):
    se,s=f(j,2),f(j,3).astype(bool); ci=np.array([[e[5] for e in r[j][0]] for r in ok]); 
    if j==1: med=np.median(se,0)
    q=np.where(s,se/np.median(se,0),0); c=[((ci[s[:,k],k,0]<=tr[k])&(tr[k]<=ci[s[:,k],k,1])).mean().round(4) for k in range(len(tr))]
    print(n,"shown",s.sum(),">5/10/30",(q>5).sum(),(q>10).sum(),(q>30).sum(),"max",q.max().round(1),"coverage",c)
m,g=f(1,2),f(2,2); s=f(1,3).astype(bool)&(a<1)[:,None]&(m!=g); r=(g/m)[s]; print("changed SE",s.sum(),"ratio quantiles",np.quantile(r,[0,.1,.5,.9,1]).round(3)); w=s&(m<5*med); print("changed though main under 5 medians",w.sum(),np.quantile((g/m)[w],[.1,.5,.9]).round(2))
