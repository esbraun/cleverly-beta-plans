from audit import *
def blocks():
    rng=np.random.default_rng(932)
    tally=Counter()
    for i in range(100):
        v=np.repeat([0.,1.],rng.integers(25,50,size=2))
        rng.shuffle(v)
        z=rng.uniform(-1,1,len(v))
        u=v-rng.uniform(.1,.9)
        y=z+10.**(-2-i%6)*rng.normal(size=len(v))
        knot=np.maximum(z,0.)**3
        for name,B in (('dummy',np.ones((len(v),1))),('interaction',np.c_[np.ones(len(v)),z]),('spline',np.c_[np.ones(len(v)),z,z*z,z**3,knot]),('close',np.c_[np.ones(len(v)),z,y])):
            x=np.c_[B,B*u[:,None]]
            b=result(x)
            tally[name]+=1
            tally['partition',name]+=int(b[0]!=normalized(v))
            tally['failed',name]+=int(b[2].any())
            tally['difference',name]+=int(any(diff(b,result(x,old))))
            for op,f in zip('rcs',compare(x,rng)):tally[op,name]+=int(f.any())
            # Force failure in the second stratum. In a model with u=v the
            # baseline terms should be unaffected, even for rounded products.
            a=np.c_[B,B*v[:,None]]
            m=B.shape[1]
            s=np.ones(len(v))
            s[np.flatnonzero(v)[0]]=0
            g,l,f=result(a,s=s)
            tally['leak',name]+=int(f[:m].any() or l[v==1,:m].any())
            if i<10:
                truth,tol=oracle(a)
                tally['oracle leak',name]+=int((result(a)[1][v==1,:m]!=truth[v==1,:m]).any())
    print(tally)
blocks()

