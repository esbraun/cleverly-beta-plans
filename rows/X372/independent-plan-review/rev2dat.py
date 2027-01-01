from check import *
def dat(kind,i):
    rg=np.random.default_rng([99,i]); n=int(__import__('os').environ.get('NN',300))
    d=L.frame(n,seed=[5,i],causes=2 if kind in('two','twow') else 1)
    if kind=='age': d.W=50+10*d.W
    if kind=='dollars': d.W=40000+15000*d.W
    if kind=='year': d.W=2010+np.round(3*d.W)
    if kind=='rare': d.W=(np.arange(n)<9)+0.
    if kind=='rareshift': d.W=(np.arange(n)<9)+1.
    if kind=='silent':
        d.W=(np.arange(n)<15)+1.; d.loc[:14,['Y1','Y2']]=0; d.loc[:14,'A']=np.arange(15)%2
    if kind=='heavy': d.W=rg.standard_t(2,n)
    if kind=='twow': d['wt']=np.exp(1.5*rg.normal(size=n))
    if kind=='tiny': d['wt']=np.where(np.arange(n)<30,1e-6,1.)
    if kind=='overlap': d.A=rg.binomial(1,1/(1+np.exp(-2.5*d.W)))
    return d
