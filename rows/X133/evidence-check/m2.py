import numpy as np
from scipy.stats import binom,norm,beta
z=norm.isf(.0125)
def T_s(m,u,y,M,bh,ph):
    # rows: treated&event, treated&none, untreated
    from math import isfinite
    R=np.array([1,1,0.]);x=np.array([bh-1,bh,0.]);c=np.array([ph-1,ph-1,-1.]);N=np.array([y,u-y,m-u],float)
    def sums(N):
        n=N.sum();Sx=N@x;Sc=N@c;Sxc=N@(x*c)
        P=Sx*Sc-Sxc; T=N@(R*((Sx-x)*(Sc-c)-(Sxc-x*c)))
        return 2*M*P/(n*(n-1))-M*M*T/(n*(n-1)*(n-2))
    t=sums(N);lo=np.array([sums(N-np.eye(3)[i]) if N[i]>0 else 0 for i in range(3)])
    w=N/N.sum();mu=w@lo
    return t,np.sqrt((m-1)*(w@(lo-mu)**2))
def enum(n,delta,se,bh=.9,ph=2,lo=100,hi=None):
    m=n//2;hi=hi or min(m,lo+45);u=np.arange(lo,hi+1);pu=binom.pmf(u,m,.5)
    sup=binom.sf(lo-1,m,.5)**2
    # table over (u, y, u') 
    rej=0
    tab={}
    for a in u:
        ys=np.arange(a+1);py=binom.pmf(ys,a,.5);k=py>1e-7
        for b in u:
            r=[T_s(m,a,y,m/b,bh,ph) for y in ys[k]]
            r=np.array(r);tab[a,b]=(r[:,0]-z*r[:,1],-r[:,0]-z*r[:,1],py[k])
    for i,a in enumerate(u):
        for j,b in enumerate(u):
            A,B=tab[a,b],tab[b,a];p=np.outer(A[2],B[2])
            q=0
            for s in(0,1): q+=p[(A[s][:,None]+B[s][None])/2>delta*se].sum()
            rej+=pu[i]*pu[j]*q
    return sup,rej/(pu.sum()**2)
if __name__=='__main__':
    for n in(340,350,360,380,400,440): print('reviewer',n,'%.6f %.4f'%enum(n,.1,.06),flush=True)
    for n in(340,350,360,400):
        se=np.sqrt((4*.5*(.25+.16)+ 0 -  0 )/n) # IC var: E[R p^2 (Y-bh)^2] - 2E[R p (Y-bh)]bh.. computed below
        # exact: IC=R*2*(Y-.9)+.9 ; var=E[4R(Y-.9)^2]-(E[2R(Y-.9)])^2
        se=np.sqrt((4*.5*(.5*.01+.5*.81)-.16)/n)
        for d in(.1,.25,.5,.75): print('true SE',n,d,'se %.4f'%se,'%.6f %.4f'%enum(n,d,se),flush=True)
