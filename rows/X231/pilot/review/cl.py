import numpy as np;from theory import ev
# shared cluster effect: correction at the cluster, Om block handled by row-independent part plus shared effect
rng=np.random.default_rng(3);out=[]
for rep in range(200):
    G=200;m=5;K=9;n=G*m;cl=np.repeat(np.arange(G),m);a=np.ones(n);thin=rng.choice(G,K,replace=False);a[thin*m]=0
    z=a-a.mean();Gm=(z*z).sum();L=z/Gm;M=np.bincount(cl,L*z);rho=.3
    V=(1-rho)*np.bincount(cl,L*L)+rho*np.bincount(cl,L)**2;S=V.sum()
    B=V-2*M*V+M*M*S;out.append((B.sum()/S,(B/(1-M)).sum()/S))
print('clustered thin cell (9 thin rows in 9 of 200 clusters, ICC .3): plain, corrected / true',np.mean(out,0).round(4))
