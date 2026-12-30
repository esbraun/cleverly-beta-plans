import numpy as np,sys,runpy
sys.stdout=open('scratch/mass.txt','w',newline='\n')
runpy.run_path('plans/rows/X369/evidence-review/repeat/mass.py')
rng=np.random.default_rng(371)
for n in (500,5000,500000):
 for k in (4,int(np.sqrt(2*n))):
    j=2*n;w=np.sqrt(j/k);t=n-k+k*w
    h,x,y=[rng.binomial(r,.2,30000) for r in (k,n-k,n)]
    a=(w*h+x)/t;b=y/n
    shifts=[(.5*v*(a-z)/(t-v),c) for v,r,s in [(w,k,h),(1,n-k,x)] for z,c in [(1,s),(0,r-s)]]
    var=(1-1/j)*(sum(d*d*c for d,c in shifts)+.25*n*b*(1-b)/(n-1)**2-sum(d*c for d,c in shifts)**2/j)
    ratio=var/(.04*((w*w*k+n-k)/t**2+1/n))
    print(j,k,np.round([ratio.mean(),ratio.std(),(abs(ratio-1)>.1).mean()],5))
for j in (100,10000):
 h=rng.binomial(j,1/j,50000)
 print('equal mass sparse',j,(h==0).mean())
