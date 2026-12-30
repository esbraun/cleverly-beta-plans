"""The orthonormal rule on the designs of the independent review (B1, B5, M2) and with weights of zero: largest change of a column by coding or row order."""
import numpy as np
def gs(phi,w):
    """T with phi T orthonormal under w: the constant first when a column is one, then the declared order; positive diagonal."""
    w=w/w.mean();p=phi.shape[1];c=[j for j in range(p) if np.ptp(phi[w>0,j])==0][:1];o=c+[j for j in range(p) if j not in c];s=np.sqrt((w[:,None]*phi**2).mean(0));R=np.linalg.qr(np.sqrt(w/len(w))[:,None]*(phi/s)[:,o],mode="r");R=R*np.sign(np.diag(R))[:,None]
    T=np.zeros((p,p));T[o,:]=np.linalg.inv(R)/s[o][:,None];return T
D=lambda X,w=None:X@gs(X,np.ones(len(X)) if w is None else w)
if __name__=="__main__":
    r=np.random.default_rng(1)
    for n in(600,6000,60000):
        i=np.arange(n)
        for nm,u in(("cycled",i%3),("sorted",i*3//n)):
            X=np.c_[np.ones(n),u==1,u==2]*1.;q=r.permutation(n);m=[]
            for h in(2,50,300): Y=X.copy();Y[:,1]+=h;m.append(abs(D(X)-D(Y)).max())
            w=r.exponential(size=n);w[r.random(n)<.1]=0;Y=X.copy();Y[:,1]=Y[:,1]*7+50;print(f"balanced factor {nm} n={n}: shift 2, 50, 300",*[f"{v:.0e}" for v in m],f"| row order {abs(D(X)[q]-D(X[q])).max():.0e} | weights with zeros {abs(D(X,w)-D(Y,w)).max():.0e} | another reference level {abs(D(X)-D(np.c_[np.ones(n),u==0,u==2]*1.)).max():.1f}")
    n=600;v=r.normal(size=n)
    for h in(0,100,300): X=np.c_[np.ones(n),v,v+3e-5*np.sin(np.arange(n))];Y=X.copy();Y[:,1:]+=h;print("near copy, shift",h,f"rcond {1/np.linalg.cond(Y.T@Y):.0e} change {abs(D(X)-D(Y)).max():.0e}")
    u=np.arange(n)%2;X=np.c_[u,1-u]*1.;Z=D(X);print("two complementary groups, no intercept: rows that load two columns",int(((Z!=0).sum(1)>1).sum()))
    print("negative unit: sign of the column",np.sign(D(np.c_[np.ones(n),-v])[0,1]*D(np.c_[np.ones(n),v])[0,1]))
