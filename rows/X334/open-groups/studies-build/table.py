"""Assemble readings by key, never substituting a screen factor for a full refit."""
from pilot import pd,out
m=pd.read_csv(out.parent/'registered-margins.csv')
g=pd.read_csv(out.parent/'se-length-refits.csv')
r=pd.concat(pd.read_csv(path) for path in out.glob('read-*.csv'))
c=pd.concat(pd.read_csv(path) for path in out.glob('cost-*.csv'))
keys=['study','group']
d=m[keys+['mean']].rename(columns={'mean':'rev15_probe_only'}).merge(
    c[keys+['multiple','hours','label']],how='left',validate='1:1').merge(
    r,on=keys,how='left',validate='1:1').merge(g[keys+['gate']].rename(columns={'gate':'registered_gate'}),how='left',validate='1:1')
d.gate=d.gate.fillna(d.registered_gate)
for i,x in d[d.after.isna()].iterrows():
    if x.study in {'hazard-time-varying-multinode','mtp-policy-variance'}:
        d.loc[i,['before','after']]=['invalidated study','new declaration']
    elif x.group.endswith(' (other cell)'):
        d.loc[i,'gate']='derived SE slope'
        parts=d[(d.study==x.study)&d.group.str.startswith('root_n_and_efficiency/')]
        if parts.empty or parts.multiple.isna().all():d.loc[i,'after']='rev 15 stands'
        elif parts.after.eq('True').all() or parts.after.eq(True).all():
            d.loc[i,['before','after']]=['True','True']
        else:d.loc[i,'after']='incomplete ladder'
    elif pd.isna(x.multiple):
        d.loc[i,'after']='rev 15 stands'
    else:d.loc[i,'after']='awaiting keys'
d.loc[d.after.eq('rev 15 stands'),'before']='rev 15'
d.after=d.after.astype(str)
d.refitted=d.refitted.fillna(0).astype(int)
if (out/'ledger.csv').exists():
    d=d.merge(pd.read_csv(out/'ledger.csv')[['study','manifest']],on='study',how='left')
d.to_csv(out/'readings.csv',index=False,lineterminator='\n')
print(d.groupby(['study','after']).size().unstack(fill_value=0).to_string())
print(d.groupby('study').refitted.sum().sum(),d.max_replay_error.max(),d.max_base_error.max())

