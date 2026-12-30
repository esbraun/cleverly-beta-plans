import numpy as np
from scipy.stats import t
from cleverly.inference._hidden import Node,Population,PolicyRecord
from cleverly.inference.influence import ParameterEstimate as PE
Z=1.959963984540054
def check(count,m,f,z,c,q):
    J=len(count);n=J*m;i=np.arange(n);a=i//m
    y=np.where(a<J//2,i%m<count[a],i%m>=count[a]).astype(float)
    p=np.where(np.arange(J)<J//2,count/m,1-count/m)
    rep=lambda x:np.broadcast_to(x,(n,len(x)))
    g=rep(np.ones(J)/J);coin=rep([.5,.5])
    last=Node(a,g,g,i>=0);first=Node(i%2,coin,coin,i>=0)
    for nodes in [(last,),(first,last)]:
        pop=Population(i,np.ones(n),y,(len(nodes),None),nodes)
        def arm(k):
            b=np.where(np.arange(J)<J//2,1+.6*k,1-.6*k)/J
            h=b@p;d=J*b[a]*(y-p[a])
            rec=PolicyRecord(pop,(coin,rep(b))[-len(nodes):],
                (rep([h,h]),rep(p))[-len(nodes):],(i*0.,y-p[a])[-len(nodes):])
            return PE(str(k),h,d,d@d/n**2,n,n,scale='level',bounds=(0.,1.),_record=rec)
        l,r=arm(1),arm(-1);d=l.influence_curve-r.influence_curve
        e=PE('delta',l.psi-r.psi,d,d@d/n**2,n,n,bounds=(-1.,1.),components=(l,r))
        se=np.sqrt(e.variance);truth=.6*(2*q-1)
        assert e.interval_scale=='skew_t'
        assert np.allclose([e.std_error/se,(e.psi-truth)/se,abs(e.psi-e.ci[int(z<0)])/e.std_error],[f,z,c],rtol=1e-8)
def show(f,z,c):
    U=f<=1.3*(1+1e-9);A=np.where(U,1,f)
    smooth=1+(f-1)*np.clip((f-1.1)/.4,0,1)
    hit=lambda m:abs(z)<=c*m
    p=hit(1)[U].mean()
    print(len(f),U.sum(),*(round(float(i),5) for i in
      [1-U.mean(),p,np.sqrt(p*(1-p)/U.sum()),(z[U]>c[U]).mean(),(z[U]<-c[U]).mean(),
       hit(A).mean(),hit(f).mean(),(abs(z)<=Z).mean(),hit(1).mean(),hit(smooth).mean(),
       hit(smooth)[U].mean(),hit(f)[U].mean(),A.mean(),f.mean(),smooth.mean(),
       (abs(f-1.3)<.01).mean()]))
if __name__=='__main__':
 for J,m,q in [(50,100,.011),(40,100,.01),(30,100,.01),(20,100,.0115),(50,25,.04),(20,50,.1)]:
    seed=[6172026,J,m];n=m*J
    E=np.random.default_rng(seed).binomial(m,q,(50000,J));p=E/m
    s,u,v=[(E*(1-p)**j+(m-E)*(-p)**j).sum(1) for j in (2,3,4)]
    z=(E.sum(1)-n*q)/np.sqrt(s)
    empty=((E==0)|(E==m)).sum(1)
    crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/(n-m*empty),1e-12)))
    c=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*Z**2+1))
    f=np.sqrt(1+empty*((1-.025**(1/m))*m/Z)**2/s)
    for j in [0,np.argmin(f),np.argmax(f)]:check(E[j],m,f[j],z[j],c[j],q)
    print(J,m,q,'shift',round((E.sum(1)[f<=1.3000000013].mean()-n*q)/np.sqrt(n*q*(1-q)),4))
    show(f,z,c)
