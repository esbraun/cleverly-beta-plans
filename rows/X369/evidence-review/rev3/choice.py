import numpy as np,sys
sys.stdout=open('scratch/choice.txt','w',newline='\n')
for j in [100,300]:
 for link in [1,0]:
  rng=np.random.default_rng([369,j]);m=j//5;res=[]
  for _ in range(200):
    w,e,c=rng.normal(size=(3,100,5,m))
    z=w if link else c
    s=w.sum(2);t=z.sum(2);train=t.sum(1)[:,None]-t
    k=np.where(train>0,1,-1)
    y=k[:,:,None]*w+.2*e;err=y.mean((1,2))
    d=(y.mean(2,keepdims=True)-y)/(j-5);r=d.copy()
    for l in range(5):
        flip=np.where(train[:,l,None,None]>z,1,-1)-k[:,l,None,None]
        flip[:,l]=0
        r+=flip*s[:,l,None,None]/j
    h,b=[u.std((1,2))*np.sqrt(j-1) for u in (d,r)]
    diff=k.min(1)!=k.max(1)
    res.append([err,h,b,diff])
  a,h,b,d=np.hstack(res);d=d.astype(bool)
  print(j,link,'main held diff held-agree held-diff widen25% widen-all25% SE/SD main held',np.round([(abs(a)<1.96*b).mean(),(abs(a)<1.96*h).mean(),d.mean(),(abs(a)<1.96*h)[~d].mean(),(abs(a)<1.96*h)[d].mean(),(abs(a)<1.96*h*(1+.25*d)).mean(),(abs(a)<2.45*h).mean(),b.mean()/a.std(),h.mean()/a.std()],5))
