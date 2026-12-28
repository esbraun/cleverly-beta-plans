import pickle,numpy as np
L={k:pickle.load(open(f'd4_{k}.pkl','rb')) for k in ('rows_hazard_a_V','rows_competing_V_1','rows_competing_V_2','rows_competing_a_V_1','rows_competing_a_V_2')}
lost={}
for k,R in L.items():
    s=np.array([q['s'] for q in R]);se=np.array([q['se'] for q in R]);psi=np.array([q['psi'] for q in R]);t=R[0]['t'];df=np.array([q['df'] for q in R]);w=s>.1
    from scipy import stats
    crit=np.where(df<39,stats.t.ppf(.975,df),1.96); sd=psi.std()
    print(k,len(R),w.sum(),'se ratio %.2f'%(se[w].mean()/se[~w].mean()),'cover rep %.3f true sd %.3f'%(np.mean([q['cov'] for q,x in zip(R,w) if x]),np.mean(abs(psi-t)[w]<=crit[w]*sd)))
    if 'comp' in k:
        for q,x in zip(R,w): lost[q['r']]=lost.get(q['r'],False)|bool(x)
print(sum(lost.values()),len(lost))
