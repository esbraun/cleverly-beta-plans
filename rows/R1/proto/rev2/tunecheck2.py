# Law NA, treated arm: relative L2(g) error of alpha_hat (riesz_proto.py, c1 in {1, 1/2}) per
# interior-knot count k, 3 training samples of 0.9 n rows each; evaluated on the quadrature grid.
import numpy as np
exec(open('riesz_proto.py').read())
exec(open('dense.py').read().split("for law,(lg,lq)")[0].replace("def bs(","def bs_q(").replace("def dense(","def dense_q("))
lg,lq=LAWS["NA"]; g1=ex(lg()); Wq=np.column_stack([W1,W2,W3]); rng=np.random.default_rng(5)
for n in (1000,4000,16000):
    res={}
    for rep in range(3):
        m=int(0.9*n); W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
        g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g)
        for k in (0,1,2):
            Bs=dense(W,W,k); Bq=dense(Wq,W,k)
            for c1 in (1.0,0.5):
                ah=Bq@fit(Bs*(A==1)[:,None],Bs,c1)
                res.setdefault((k,c1),[]).append(np.sqrt(np.sum(pw*g1*(ah-1/g1)**2)/np.sum(pw/g1)))
    print(n, " ".join(f"k={k},c1={c}:{np.mean(v):.3f}" for (k,c),v in res.items()))
