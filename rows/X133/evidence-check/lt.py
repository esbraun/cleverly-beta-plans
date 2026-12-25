import sys,numpy as np
from scipy.stats import norm
from concurrent.futures import ProcessPoolExecutor
from pilot import third_order,basis
D=.75
def law(m,rng):
    X=rng.random((m,3)); g=1/(1+np.exp(-(.8*(X[:,0]-.5)+.6*(X[:,1]-.5)-.4*(X[:,2]-.5)))); return X,g,(X[:,0]-.5)+(X[:,1]-.5)
H=lambda X:np.sqrt(12)*(X[:,0]-.5)
def cell(a):
    kind,n,K,q,R,seed=a
    rng=np.random.default_rng([seed,n,K,sum(map(ord,kind))]);m=n//K
    XM,gM,bM=law(400000,np.random.default_rng(3));BM=basis(XM,q);S=(BM*gM[:,None]).T@BM/len(BM);e=np.mean(gM*H(XM)**2)
    def ts(prod,scale): t=(prod/e/scale)**.5; return scale*t,t   # raw outcome err, prop err
    def sen(tb,tp):
        p=1/gM+tp*H(XM);d=tb*H(XM); m1=gM*p*(-d)+bM+d
        return np.sqrt((np.mean(gM*p**2*(1+d**2)+2*gM*p*(-d)*(bM+d)+(bM+d)**2)-m1.mean()**2)/n)
    scale={'study':24.,'even':1.,'mixed':1.}[kind]; se=sen(0,0)
    for _ in range(5): tb,tp=ts(D*se,scale); se=sen(tb,tp)
    if kind=='mixed': tb,tp=ts(D*se*2,scale)
    out=[]
    for r in range(R):
        z=[]
        for v in range(2 if kind=='mixed' else 1):
            X,g,b=law(m,rng);A=(rng.random(m)<g)*1.;Y=b+rng.normal(size=m)
            f=0. if v else 1.
            T,V=third_order(basis(X,q),[(1,A,A*(b+f*tb*H(X)-Y),A*(1/g+f*tp*H(X))-1,S)]);z.append((T,V**.5,f))
        if kind=='mixed': out.append(((z[0][0]+z[1][0])/2-norm.isf(.0125)*(z[0][1]+z[1][1])/2>D*se,0,z[1][0]/z[1][1]))
        else: T,s,_=z[0]; Z=(T-D*se)/s; out.append((Z>norm.isf(.025/K),0,Z))
    o=np.array(out);return kind,n,K,q,R,o[:,0].sum(),np.std(o[:,2]),tb*e**.5,tp*e**.5
if __name__=='__main__':
    J=eval(__import__('sys').argv[1])
    with ProcessPoolExecutor(2) as p:
        for r in p.map(cell,[(k,n,K,q,R//2,s) for k,n,K,q,R in J for s in (1,2)]): print(r[:5],r[5],'rate %.5f sdZ %.3f err %.2f %.3f'%(r[5]/r[4],*r[6:]),flush=True)
