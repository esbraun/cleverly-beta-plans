exec(open('scratch/faults.py').read().split('seal=copy()')[0])
seal=copy()
g=m.K.gates_of(table,m.SPEC)
fit='ltmle_cross_fitted_estimated'
est='ey_regimen[adverse]'
stems=m.K.stems_by_fit(key,m.SPEC,g)[fit]
target=next(c for c in stems if '-'+est+'__' in c)
files=m.K.key_files(here)
absent=[c for c in stems if 'adverse' in c]; blocks=files.moments.loc[~files.moments.cell.isin(absent)]
swap={100:101,104:102,105:106}
lost=[]
for lo,hi in seal['draws'][fit]:
 rows=pd.DataFrame([(c+'__'+a,i) for c in stems if c not in absent for a,_ in m.S.ARMS for i in range(lo,hi)],columns=['cell','replicate'])
 gone=[dict(fit=fit,design=key[0],sizes=key[1],clusters=5,estimand=c.split('-',2)[2].split('__')[0],replicate=swap.get(i,i) if c==target else i,error='NotReported') for i in range(lo,hi) for c in absent]
 m.check_draws(rows,gone,[fit],lo,hi)
 lost.extend(gone)
lost=pd.DataFrame(lost)
print('accepted lost',sum(lost.estimand==est),'unique',lost[lost.estimand==est].replicate.nunique())
again,ran=m.K.replay(key,blocks,lost,spec=m.SPEC,gates=g)
print(ran,again[again.cell==target].decision.tolist())
blocks.to_parquet(here/'property-moments.parquet',index=False)
lost.to_csv(here/'property-lost.csv',index=False)
again.to_csv(here/m.K.LOOKS_FILE,index=False)
m.check_key(here,key,g,code)
m.seal(here,seal['stamp'],seal['draws'])
read()
print('preseal and sealed reading accepted')
try:
 m.check_draws(pd.DataFrame(),[dict(fit=fit,estimand=c.split('-',2)[2].split('__')[0],replicate=0) for c in stems],[fit],0,1)
except ValueError as exc:print('all individually lost',exc)

