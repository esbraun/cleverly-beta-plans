import numpy as np,sys
sys.stdout=open('scratch/split.txt','w',newline='\n')
rng=np.random.default_rng(369)
for J in (40,400,4000):
 n=J//4
 for balanced in (True,False):
    a,b=rng.binomial([n,3*n],.5,(50000,2)).T
    if balanced:a,b=np.rint((a+b)/4),a+b-np.rint((a+b)/4)
    x,y=2*a/n-1,2*b/(3*n)-1
    var=((x+y)/2).var()
    jack=(1-1/J)*.25*(n*(1-x*x)/(n-1)**2+3*n*(1-y*y)/(3*n-1)**2)
    print(J,balanced,'Jvar Jjack ratio outside10%',np.round([J*var,J*jack.mean(),jack.mean()/var,(abs(jack/var-1)>.1).mean()],4))
