"""B against C (normalised covariate, cap 200), fresh draws. Usage: pairs.py part of"""
import sys; part,of=int(sys.argv[1]),int(sys.argv[2])
import joint as J, numpy as np, screen as s
J.CAP=200
names="pd p 200-0.5-d 200-0.5-e 1000-0.5-d 1000-0.5-e 1000-2-d 1000-2-e 200-2-d 200-2-e 5000-2-d 5000-2-e".split()
for q,name in enumerate(names):
    if q%of!=part: continue
    n=250 if name[:4]=='5000' else 500; a=[]
    for j in range(n):
        d,tr,p=s.sample(name,842200000000+10000*q+j); w,keys=s.inputs(name,d,p)
        r=[J.fit(d,w,keys,k) for k in 'BC']
        a.append([x for k in r for x in (k[0]-tr,k[1],k[2]>20,k[3]>1e-10)])
    a=np.array(a); u=a[:,0]**2-a[:,4]**2
    print(name,n,'rmse B %.4f C %.4f'%tuple(np.sqrt((a[:,[0,4]]**2).mean(0))),'z of MSE B-C %.1f'%(u.mean()/u.std(ddof=1)*n**.5),
      'bias %.4f %.4f'%tuple(a[:,[0,4]].mean(0)),'cover %.3f %.3f'%tuple((abs(a[:,[0,4]])<1.96*a[:,[1,5]]).mean(0)) ,'past 20: %d %d'%tuple(a[:,[2,6]].sum(0)),'unsolved at 200: %d %d'%tuple(a[:,[3,7]].sum(0)),flush=True)
