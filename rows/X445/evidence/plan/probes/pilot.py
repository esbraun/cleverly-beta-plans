from replay import *
from replay import _mar_fit
from scipy.stats import binomtest
for j,n in [(3,400),(2,80),(0,80)]:
    start=process_time()
    rows=[]
    for i in range(n):
        d,Q,p,t=data(j,i)
        f=_mar_fit(d)
        b,u=Q@[1-p,p]
        x,y=[f[k].psi for k in names[:2]]
        cases=[([.5,.5],(u+b)/2),([1,-.99],u-.99*b),([1,-1,.01],u-b+.01*(u*t+b*(1-t))),([1/x,-1/y],np.log(u/b))]
        row=[]
        for m,(g,truth) in enumerate(cases):
            a=hand(f,g) if m<3 else f.contrast(lambda z:np.log(z[0]/z[1]),names[:2],gradient=lambda z:np.array(g))
            ci=compare(f,d,Q,g,a)
            if m==3: ci=np.vstack((ci,np.log(f['rr'].ci)))
            row.append(np.array([(ci[:,0]<=truth)&(truth<=ci[:,1]),ci[:,1]-ci[:,0]]))
        rows.append(row)
    print(j,n,round(process_time()-start,2))
    for m,case in enumerate(zip(*rows)):
        hit,width=np.stack(case).transpose(1,2,0)
        print(m,hit.sum(1).astype(int),np.round(width.mean(1),5),np.round(width.mean(1)/width[3].mean(),3))
        if m==0:
            for h in hit:
                print(np.round(binomtest(int(h.sum()),n).proportion_ci(),4))
            print('paired gains',np.sum(hit[2]>hit[0]),np.sum(hit[2]>hit[1]),np.sum(hit[2]<hit[1]))
    print(flush=True)
