"""Exact fit replay on law.py. Small restartable batches. Run from probes."""
from law import *
from dataclasses import replace
from pathlib import Path
import time, json, sys
root=Path(__file__).parent
V=10
truth=dict(ey_obs=5.5,ate=1.,ey0=5.,ey1=6.,att=1.,atc=1.,par=.5)
def evaluate(m,b,z,check=False):
    N=len(z)
    j=np.array([j for _,j in random_partition(N,V,seed=0)])
    x,a,y,w=[z[k].values[j] for k in ('x','a','y','w')]
    vals=dict(ey_obs=y,ate=1+x,ey0=5+x,ey1=6+2*x,att=1+x,atc=1+x,par=a*(1+x))
    for k,v in b.estimates.items():
        u=b.cv_targeting.pooled[k]
        f=vals[k]
        p=w*(a if k=='att' else 1-a if k=='atc' else 1.)
        h=p/p.sum(1,keepdims=True)
        local=(f*h).sum(1,keepdims=True)
        psi=local.mean()
        pooled=(p*f).sum()/p.sum()
        for mode,est,center,pt,mass in (
            ('cv',v,local,psi,h/V),('stack',u,pooled,pooled,p/p.sum()),
            ('repair',v,psi,psi,h/V),('truth',v,truth[k],psi,h/V)):
            ic=np.empty(N)
            ic[j]=N*mass*(f-center)
            var=ic@ic/(N*N if est is v else N*(N-1))
            e=replace(est,psi=pt,influence_curve=ic,variance=var*(est.leverage.multiplier if est.leverage else 1.))
            lo,hi=e.ci
            if check and mode in ('cv','stack'):
                for l,r in [(est.psi,pt),(est.influence_curve,ic),(est.variance,e.variance),(est.ci,e.ci)]:
                    assert np.allclose(l,r,atol=1e-10,rtol=1e-9),(m,k,mode,l,r)
            err=pt-truth[k]
            yield k+' '+mode,np.array([lo<=truth[k]<=hi,err,err**2,e.variance,hi-lo])
def run(m):
    b=trial(m)
    list(evaluate(m,b,sample(m,391,V,m==1),True))
    for block in range(32):
        path=root/f'grid{m}.txt'
        if path.exists() and len(path.read_text().splitlines())>block:continue
        start=time.process_time()
        sums={}
        for i in range(100):
            key=[391,m,block,i]
            z=sample(m,key,V,m==1)
            if i==block==0:list(evaluate(m,trial(m,key),z,True))
            for k,dv in evaluate(m,b,z):sums[k]=sums.get(k,0)+dv
        with path.open('a',newline='\n') as file:
            print(json.dumps([time.process_time()-start,{k:v.tolist() for k,v in sums.items()}]),file=file)
def report(m):
    lines=[json.loads(line) for line in (root/f'grid{m}.txt').read_text().splitlines()]
    print(m,len(lines)*100,round(sum(l[0] for l in lines),2))
    for k in lines[0][1]:
        cov,bias,mse,var,width=np.mean([l[1][k] for l in lines],0)/100
        print(k,*np.round([cov,np.sqrt(var/(mse-bias**2)),bias,width],5))
if __name__=='__main__':
    for m in (1,2,3,4,5,10):
        if len(sys.argv)==1:run(m)
        report(m)
