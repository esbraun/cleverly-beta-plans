"""Oracle nuisances (truth plugged in): does the SE shortfall need fitted nuisances? plus corrected coverage incl. levels."""
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import binom
from cleverly.inference.influence import make_estimate
P=.0005141505829491666;N=2000
NAMES=['A1','A2int','A2xA1','contrast','mu0','level_a']
def draw(cell,rng):
    r={'rare10':1-2*P,'rare11':2*P,'dense':.5}[cell]
    st=np.array([(w,a,b) for w in(0,1) for a in(0,1) for b in(0,1)]);w,a,b=st.T;p=.25+.5*w;g=.5+(r-.5)*a
    j=.5*np.where(a,p,1-p)*np.where(b,g,1-g)
    if cell=='dense': idx=rng.choice(8,size=N,p=j)
    else:
        hit=(a==1)&(b==(0 if cell=='rare10' else 1));m=j[hit].sum()
        k=max(int(binom.ppf(rng.uniform(binom.cdf(5,N,m),1),N,m)),6);q=j*hit;q2=j*~hit
        idx=np.r_[rng.choice(8,size=k,p=q/q.sum()),rng.choice(8,size=N-k,p=q2/q2.sum())]
    w,a,b=st[idx].T.astype(float);l=w+a+rng.normal(size=N);y=w+l+a+(.5+.7*a)*b+rng.normal(size=N)
    p=.25+.5*w
    q1=2*w+2*p+.25*(1-p)+1.2*r*p; g=.5+(r-.5)*a; q2=w+l+a+(.5+.7*a)*g
    Z11=a-p;Z21=np.c_[b-(.5*(1-p)+r*p),a*b-r*p];Z22=np.c_[b-g,a*b-a*g]
    return w,a,b,y,q1,q2,Z11,Z21,Z22
def one(arg):
    cell,i=arg;rng=np.random.default_rng([99231,{'rare10':1,'rare11':2,'dense':3}[cell],i])
    w,a,b,y,q1,q2,Z11,Z21,Z22=draw(cell,rng);n=N
    A=np.zeros((n,2,3));D=np.zeros((n,2,3));A[:,0,0]=Z11;A[:,1,1:]=Z22;D[:,0,0]=Z11;D[:,0,1:]=Z21;D[:,1,1:]=Z22
    G=np.einsum('ntp,ntq->pq',A,D)/n;Y=np.c_[y-q1,y-q2]
    psi=np.linalg.solve(G,np.einsum('ntp,nt->p',A,Y)/n);res=Y-D@psi
    Gi=np.linalg.inv(G);H=np.einsum('ntp,pq,nsq->nts',D,Gi,A)/n
    I=np.eye(2)-H;x,z,o=I[:,0,0],I[:,1,1],I[:,0,1];sx,sz=np.sqrt(x),np.sqrt(z)
    R=np.zeros_like(I);R[:,0,0]=1/sx;R[:,1,1]=1/sz;R[:,0,1]=-(o/(sx+sz))/(sx*sz)
    Z=np.c_[a,b,a*b];adj=y-Z@psi;mu0=adj.mean();mz=Z.mean(0);out=[]
    truth=np.array([2,.5,.7,3.2,1.0,4.2]) # E Y(0)=E[2W]=1
    for rr in (res,np.einsum('nij,nj->ni',R,res)):
        ic=np.einsum('ntp,nt->np',A,rr)@Gi.T
        cur=np.c_[ic,ic.sum(1),adj-mu0-ic@mz,adj-mu0-ic@mz+ic.sum(1)]
        pt=np.r_[psi,psi.sum(),mu0,mu0+psi.sum()]
        row=[]
        for q in range(6):
            e=make_estimate('x',pt[q],cur[:,q],n=n,cluster=None,scale='difference' if q<4 else 'level',alpha=.05,outcome_family='gaussian',rule_widened=False)
            lo,hi=e.ci;row.append((pt[q]-truth[q],e.std_error,lo<=truth[q]<=hi))
        out.append(row)
    return out
if __name__=='__main__':
    R=int(sys.argv[1])
    for cell in sys.argv[2:]:
        with ProcessPoolExecutor(2) as ex:a=np.array(list(ex.map(one,[(cell,i) for i in range(R)],chunksize=100)),float)
        sd=a[:,0,:,0].std(0)
        print(cell,'R',R)
        for v,nm in enumerate(('plain','corr')):
            print(' ',nm,'cov',dict(zip(NAMES,a[:,v,:,2].mean(0).round(4))),'rmsSE/SD',(np.sqrt((a[:,v,:,1]**2).mean(0))/sd).round(3),'meanSE/SD',(a[:,v,:,1].mean(0)/sd).round(3),flush=True)
