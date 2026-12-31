from retry import *
from time import process_time
from collections import Counter
start=process_time()
install()
for c in (0,-4,-7,-9):
    for s in (.1,.3,1):
        cnt=Counter()
        worst=0
        for seed in range(200):
            g=np.random.default_rng(seed)
            x=g.normal(size=400)
            a=g.binomial(1,expit(x))
            q=expit(c+s*x)
            rescues.clear()
            try: f=M().fit(q[:,None],a)
            except p.DataError as e:
                cnt[str(e)[:30]]+=1
                continue
            if rescues:
                cnt['rescued']+=1
                worst=max(worst,max(abs(f.predict(q)-expit(f.design_matrix(q)@f.coef_))))
            else:
                o=base(M(),q[:,None],a)
                assert o.diagnostics_==f.diagnostics_ and predict(o,q).tobytes()==f.predict(q).tobytes()
                cnt['same']+=1
        print(c,s,cnt,worst,process_time()-start,flush=True)
