import numpy as np,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from sz import p
c=[.9471,.9451,.9496,.9439,.95,.9507];n1=[7996,7996,3118,3118,3998,3998];rng=np.random.default_rng(1)
g=np.linspace(.925,.965,801)
for R in (60000,90000,120000,200000):
    v=np.array([p(R,x) for x in g]);out=[]
    for add in (20000,40000,60000):
        out.append(round(np.prod([np.interp(rng.beta((a+add)*x,(a+add)*(1-x),40000),g,v).mean() for a,x in zip(n1,c)]),3))
    print('R',R,'assurance if pooled values repeat, pilot-2 size 20k/40k/60k',out)
# what the plan's rule does: draw truth .9475/.945 for all, draw pilot 2, pick R, then pass?
from scipy.stats import beta
Rs=[60000,70000,80000,100000,150000,200000,300000,400000];tab={R:np.array([p(R,x) for x in g]) for R in Rs}
for truth in (.9475,.946,.945,.944):
    stop=big=0;ps=[];N=2000
    for _ in range(N):
        h=np.array([m*x+rng.binomial(20000,truth) for m,x in zip(n1,c)]);m=np.array(n1)+20000;q=h/m
        if (beta.ppf(.995,h+1,m-h)<.945).any(): stop+=1;continue
        R=next((R for R in Rs if np.prod([np.interp(x,g,tab[R]) for x in q])>=.9),None)
        if R is None: big+=1;continue
        ps.append((R,np.interp(truth,g,tab[R])**6))
    a=np.array(ps);print('all six at',truth,'stop',stop/N,'no R up to 400k',big/N,'median R',np.median(a[:,0]),'max R',a[:,0].max(),'joint pass given run',a[:,1].mean().round(3))
