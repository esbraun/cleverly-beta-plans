"""Would a floor on the lost error help? Error below 16 roundings of the largest curve value counts as none."""
from lib import *
import inspect
src=inspect.getsource(ec._pair_lost).replace("return outside, (abs(mean) + 2.0 * error(centred)) / own","m=abs(mean) + 2.0 * error(centred)\n    return outside, 0.0 if m <= _PAIR_ROUNDING and held else m / own")
ns=vars(ec); ns2=ns.copy(); exec(src,ns2); ship=ec._pair_lost
for seed,k,m,j in ((14,4,40,40),(30,5,60,80),(5,5,60,40)):
    rng=np.random.default_rng(seed); v=np.sort(rng.choice(np.arange(-12,13),k,replace=False))/8 if m!=60 or j!=40 else np.sort(np.random.default_rng(5).choice(np.arange(-8,9),5,replace=False))/8
    one=frame(pattern(m,*v),seed=seed,binary=True); d=pd.concat([one]*j,ignore_index=True).assign(psu=np.repeat(np.arange(j),m)); d=d.assign(Z=d.S+.25)
    for name,f in (('shipped',ship),('floor',ns2['_pair_lost'])):
        ec._pair_lost=f; o=read(d,'log_ratio',cluster='psu'); print(TREE,seed,name,o)
        if name=='shipped':
            w=[]; 
            for q in range(6): w.append(read(d.sample(frac=1,random_state=q).reset_index(drop=True),'log_ratio',cluster='psu')[0])
            print('   six row orders:',w)
    ec._pair_lost=ship
