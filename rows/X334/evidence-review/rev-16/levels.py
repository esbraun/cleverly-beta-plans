from grid import *
def levels(J,m,q,R,seed,check=0):
    # first coin follows natural in both policies, last has J+1 levels
    # last randomized with twice as much mass in control as all active combined
    n=10*J*m;g=np.r_[9/10,np.full(J,1/(10*J))]
    risks=np.r_[.01,np.repeat(q,J)]
    w=np.r_[-1,np.ones(J)/J]*.6
    rng=np.random.default_rng(seed)
    N=rng.multinomial(n,g,R);E=rng.binomial(N,risks);p=E/N
    D=n*w/N
    s,u,v=[((E*(1-p)**j+(N-E)*(-p)**j)*D**j).sum(1) for j in (2,3,4)]
    z=((p-risks)*w).sum(1)*n/np.sqrt(s)
    crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/n,1e-12)))
    side=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*1.959964**2+1))
    T=((((1-.025**(1/N))*w/1.95996398454)**2)*((E==0)|(N==E))).sum(1)
    f=np.sqrt(1+n*n*T/s)
    return f,z,side
if __name__=='__main__':
 for J in [2,3,4,5,6,8,10,15,20,30]:
    for q in [.001,.003,.005,.007,.009,.012,.015]:
        x=levels(J,100,q,5000,314)
        f,z,c=x;U=f<=1.3000000013
        if U.sum()>=20 and (abs(z[U])<=c[U]).mean()<.93:print(J,q,end=' ');report(x)
