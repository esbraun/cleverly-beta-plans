"""Reconstruct only Rare covariates and outcomes, never fit. Inspect cut-local groups."""
from msm_cumulative_bound import *
import ast
from scipy.stats import beta
from tests.studies import msm_cumulative_bound as design
separated=[]
for index in range(5200):
    data=design.sample("Rare",index%4000,2 if index<4000 else 3)
    a=data[(data.A1==1)&(data.A2==1)]
    # With overlapping W ranges at L2=1 the slope must vanish there and the
    # intercept plus L coefficient must vanish. Only a pure L2=0 can separate.
    high=a[a.L2==1]
    groups=[high.loc[high.Y==y,'W'].to_numpy() for y in [0,1]]
    assert max(map(min,groups))<min(map(max,groups))
    lower=a[a.L2==0].Y
    assert len(lower)
    if lower.nunique()==1:
        assert lower.iloc[0]==1
        separated.append(index)
assert [i-4000 for i in separated if i>=4000]==[24,139,387,536,639,908]
separated=[i for i in separated if i<4000]
print("quasi separation",separated)
fail=csv('property-failures')
assert sorted(fail.replicates)==separated
# Read the two literal refusal messages and list from source without running the wrapper.
tree=ast.parse((P/'run_shard.py').read_text(encoding='utf8'))
assigns={n.targets[0].id:n.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
assert sorted(map(int,ast.literal_eval(assigns['SEPARATED'].args[0])))==separated
where=ast.literal_eval(assigns['WHERE'])
assert {where+ast.literal_eval(v.right) for v in assigns['REFUSALS'].elts}==set(fail.message)
assert all('/Rare__' in key for key in fail.group_id)
assert set(fail.replicates[fail.message.str.contains('converge')])=={858,2517}
print('failed draws per shard',fail.groupby(fail.replicates//500+1).size().to_dict())
print(fail.groupby('message').replicates.apply(list).to_dict())
print('shards',[(s['shard'],s['invocations']) for s in manifest['generated_with']['shards']])
for k,f in batches(['cell','covered','record_shown','record_ratio','record_reach','record_status','record_warned','record_followers','record_before','record_other_covered','record_clipped']):
    b=f.iloc[::2].reset_index(drop=True)
    o=f.iloc[1::2].reset_index(drop=True)
    assert (b.cell==k+'__bounded').all()
    if (o.record_shown==0).any():
        print(k,'open',o.record_before.value_counts().to_dict(),o.record_status.value_counts().to_dict(),
              'public hits',sum(o.record_other_covered==1),'would cover among hidden',o.loc[o.record_shown==0,'covered'].sum())
    if k not in ('E1','E2','Mix','Rare','C1','I8','C2'): continue
    R,H=b.record_ratio,b.record_reach
    for name,ix in [('shown',b.record_shown==1),('R 0.94-0.95 high H',(R>=.94)&(R<.95)&(H>=.65)),
                    ('R 0.95-0.96 high H',(R>=.95)&(R<.96)&(H>=.65)),
                    ('H 0.60-0.65 low R',(H>=.60)&(H<.65)&(R<.95)),
                    ('H 0.65-0.70 low R',(H>=.65)&(H<.70)&(R<.95)),
                    ('shown no recorded warning',(b.record_shown==1)&(b.record_warned==0))]:
        n=ix.sum()
        if n:
            h=b.covered[ix].sum()
            print(k,name,h,n,round(h/n,5),round(o.covered[ix].mean(),5),
                  '99%',0 if h==0 else round(beta.ppf(.005,h,n-h+1),5),1 if h==n else round(beta.ppf(.995,h+1,n-h),5))
    if k=='Rare':
        print('Rare status',b.loc[b.record_shown==1,'record_status'].value_counts().to_dict())
        print('rare clipped among shown',sum(b.loc[b.record_shown==1,'record_clipped']>0))
