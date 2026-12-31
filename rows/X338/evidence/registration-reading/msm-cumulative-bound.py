"""Independent reconstruction from interval endpoints and term codes."""
from msm_cumulative_bound import *
from scipy.stats import binom,betabinom,beta,t
from collections import Counter,defaultdict
page=(E/'msm-cumulative-bound.md').read_text(encoding='utf8')
def close(x,y):
    np.testing.assert_allclose(x,y,atol=2e-10,rtol=1e-10,equal_nan=True)
def limits(h,n):
    return beta.ppf(.005,h,n-h+1),beta.ppf(.995,h+1,n-h)
def checkprint(value,txt):
    assert f'{value:.{len(txt.split(".")[1])}f}'==txt,(value,txt)
for name,digest in manifest['sha256'].items():
    with (D/name).open('rb') as handle:
        assert hashlib.file_digest(handle,'sha256').hexdigest()==digest,name
print('hashes',len(manifest['sha256']))
r=csv('readings').set_index(['stream','group','part'])
g=csv('gates').set_index(['stream','gate'])
p=csv('properties').set_index('cell')
terms=csv('terms').set_index(['stream','term'])
fail=csv('property-failures')
assert all(x.index.is_unique for x in (r,g,p,terms))
print(len(r),len(g),len(p),len(terms))
assert len(fail)==21 and fail.replicates.nunique()==21
assert set(fail.attempt)=={1}
assert set(fail.replicates)==set(map(int,re.search(r'Rare\*\*: ([\d, ]+)',(P/'rare-failures.md').read_text(encoding='utf8'))[1].split(', ')))
count=Counter()
tallies=Counter()
for k,f in batches(['cell','replicate','n','truth','estimate','std_error','covered','record_low','record_high','record_eligible','record_shown','record_ratio','record_reach','record_terms','record_omission_mean','record_other_covered','record_clipped','record_prefix_clipped','record_status','record_before','record_warned']):
    cfg=streams[k]
    m=cfg['draws']
    ids=set(range(m))-(set(fail.replicates) if k=='Rare' else set())
    assert set(f.n)=={cfg['n']}
    assert (f.covered==((f.record_low<=f.truth)&(f.truth<=f.record_high))).all()
    b,o=[f.loc[f.cell==k+'__'+arm].set_index('replicate').sort_index() for arm in ['bounded','open']]
    assert not (o.record_clipped+o.record_prefix_clipped).any()
    assert b.record_eligible.all()
    H=b.covered.astype(bool)
    R=o.covered.astype(bool)
    low=b.record_ratio<.95
    high=b.record_reach>=.65
    caught=low&high
    shown=~caught
    assert (shown==b.record_shown).all() and (caught==(b.record_status=='truncated_cumulative_plugin')).all()
    print(k,'clipped',sum(b.record_clipped>0),'shown',sum(shown),'open hidden',sum(o.record_shown==0),'hits',sum(H),sum(R))
    count['open lost']+=sum(o.record_shown==0)
    if k in ('C1','C2','I8','Rare'):
        z=b[shown]
        print(' shown',z.record_status.value_counts().to_dict(),'R',z.record_ratio.min(),z.record_ratio.max(),'H',z.record_reach.min(),z.record_reach.max(),'warned',sum(z.record_warned>0),'miss both',sum(shown&~H&~R),'bounded only miss',sum(shown&~H&R),'open only miss',sum(shown&H&~R))
        if k=='Rare':
            for sel in [shown,shown&(b.record_warned==0),caught]:
                print(' Rare',sum(sel),sum(H&sel),sum(R&sel),limits(sum(H&sel),sum(sel)))
            print(' Rare open public on open selection',sum(o.record_other_covered==1),sum(o.record_shown))
            for h in [sum(H),sum(R)]: print(h/4000,(h+21)/4000)
    for arm,x in [('bounded',b),('open',o)]:
        assert x.index.is_unique and set(x.index)==ids
        cell=k+'__'+arm
        q=p.loc[cell]
        gated=any(spec['arm']==arm for spec in cfg['gates'])
        assert q.role==('positive' if gated else 'diagnostic') and q.passed and q.property_passed
        sd=x.estimate.std()
        bias=x.estimate.mean()-x.truth.iloc[0]
        lo,hi=limits(x.covered.sum(),len(x))
        ratio=x.std_error.mean()/sd
        std=bias/sd
        close([len(x),m-len(x),sd,bias,lo,hi,ratio,std,x.covered.mean()],
              [q.replicates,q.failed_replicates,q.empirical_se,q.bias,q.coverage_ci_lower,q.coverage_ci_upper,q.se_ratio,q.standardized_bias,q.coverage])
        line=next(l for l in page.splitlines() if '| `'+cell+'` |' in l)
        assert f'n = {cfg["n"]:,}' in line and ('"auto"' if cfg['bound']=='auto' else 'bound '+str(cfg['bound'])) in line
        assert line.endswith(' pass |' if gated else ' reported |')
        vals=re.search(r'coverage ([.\d]+) to ([.\d]+), SE ratio ([.\d]+), standardized bias ([-.\d]+)',line)
        for v,s in zip((lo,hi,ratio,std),vals.groups()): checkprint(v,s)
        count['positive' if gated else 'diagnostic']+=1
    groups={'all':shown|caught,'shown':shown,'caught':caught,'added':shown&low,'reach_only':shown&high,'neither':shown&~low&~high}
    events=dict(groups,reference=R,miss=~H,hit=H,retained=H|~R)
    for spec in cfg['gates']:
        a=g.loc[k,spec['gate']]
        n=spec['first']
        null=spec['excluded_rate']
        ev=events[spec['event']][groups[spec['group']]]
        h=ev.sum()
        first=ev.iloc[:n].sum()
        if null is None:
            req={'Mix':dict(shown=29000,caught=12000,added=27000)}.get(k,dict(shown=12000,caught=4500))[spec['event']]
            conflict=False
        else:
            req=int(binom.ppf(.995,n,null))+1
            conflict=h<=null*len(ev)
            assert binom.sf(req-1,n,null)<=.005<binom.sf(req-2,n,null)
        assert a.arm==spec['arm'] and a.group==spec['group'] and a.event==spec['event']
        assert req==spec['required']==a.required and n==a.quota and conflict==a.conflict
        assert first>=req and len(ev)>=n and not conflict and a.verdict=='pass'
        close([a.hits,a.eligible,a.rate,a['first'],a.plug_in,a.predictive],
              [h,len(ev),h/len(ev),first,binom.sf(req-1,n,h/len(ev)),betabinom.sf(req-1,n,h+.5,len(ev)-h+.5)])
        count['gate']+=1
    for (group,part),row in r.loc[k].iterrows():
        ix=b.index[groups[group]]
        if part!='all': ix=ix[:int(part.split()[1])]
        n=len(ix)
        vals=[n]
        for x in [b.loc[ix],o.loc[ix]]:
            hits=x.covered.sum()
            mean=x.estimate.mean()
            rms=np.sqrt((x.std_error**2).mean())
            sd=x.estimate.std()
            vals.extend([hits,x.covered.mean(),mean,mean-b.truth.iloc[0],sd,rms,rms/sd])
        h,ref=H.loc[ix],R.loc[ix]
        vals.extend([(h&ref).sum(),(h&~ref).sum(),(~h&ref).sum(),ref.mean()-h.mean(),o.record_shown.loc[ix].sum(),(o.record_other_covered.loc[ix]==1).sum(),b.record_omission_mean.loc[ix].mean()])
        close(row.to_numpy(dtype=float),vals)
        count['reading']+=1
        if k in ('E1','E2','Mix') and n and part=='all':
            print(group,n,n/m,h.mean(),limits(h.sum(),n)[0],ref.mean(),'net',ref.sum()-h.sum())
    codes=defaultdict(Counter)
    for text,times in b.record_terms.value_counts().items():
        for name,code in json.loads(text).items(): codes[name][code]+=times
    for name,weights in codes.items():
        vals=np.zeros(15,dtype=int)
        for code,times in weights.items():
            eligible,vis,lw,hg,hit,ref,shared,sup,now=[v=='1' for v in code]
            lost=eligible and not vis
            assert lost==(eligible and lw and hg)
            vals+=times*np.array([1,eligible,vis,code[4]!='-',hit,ref,vis and hit,vis and ref,lost and hit,lost and ref,lost,lost and not shared,sup,sup and not now,sup and not now and not shared])
        close(terms.loc[k,name].to_numpy(),vals)
        count['term']+=1
    del b,o,x,f
print(count)
assert (count['term'],count['reading'],count['gate'])==(len(terms),len(r),len(g))
print('O totals',terms.loc['O'].sum().to_dict())
print('S N O total losses',terms.groupby(level=0).interval_lost.sum().to_dict())
print('harm ranges')
for arm in ['bounded','open']:
    x=p.loc[p.index.str.match('^[CI].*__'+arm)]
    print(x.coverage.min(),x.coverage.max(),x.se_ratio.to_dict(),x.standardized_bias.to_dict())
for cell,v in re.findall(r'properties\[msm_cumulative_bound/(\w+)\]:coverage\x60 \| ([.\d]+)',page):
    checkprint(p.loc[cell,'coverage'],v)
for k,group in [('E1','shown'),('E2','shown'),('Mix','shown'),('Mix','added')]:
    z=r.loc[k,group,'all']
    n=int(z.draws)
    line=next(l for l in page.splitlines() if f'| {n:,} |' in l)
    assert f'| {z.draws/streams[k]["draws"]:.3f} | {z.bounded_coverage:.4f} | {limits(z.bounded_hits,n)[0]:.4f} | 0.90 | {z.open_coverage:.4f} |' in line
x=pq.read_table(D/'replicates.parquet',use_threads=False).to_pandas(use_threads=False)
assert len(x)==x.replicate.nunique()==400 and set(x.n)=={6000}
hit=(x.ci_lower<=x.truth)&(x.truth<=x.ci_upper)
assert (hit==x.covered).all()
sd=x.estimate.std()
bias=(x.estimate-x.truth).mean()
ci=bias+t.ppf([.005,.995],399)*sd/20
ratio=x.std_error.mean()/sd
print('primary',hit.sum(),ci,bias/sd,ratio,limits(hit.sum(),400))
a=csv('performance-tests').iloc[0]
close([*ci,bias/sd,ratio,hit.mean()],[a.bias_ci_lower,a.bias_ci_upper,a.standardized_bias,a.se_ratio,a.coverage])
assert a.passed and max(abs(ci))<sd*.25 and limits(hit.sum(),400)[0]>.90
assert f'{ci[0]:.4f} to {ci[1]:.4f} | {hit.mean():.4f} | {ratio:.4f} | pass' in page
assert not len(csv('equivalence'))
w=D.parent/'working_model_few_events'
audit=json.loads((P/'evidence/audit/delta-C.json').read_text())
print('WFE',audit['totals'][w.name])
for key,v in audit['terms'].items():
    if key.startswith(w.name+'/all/interval/'): print(key,v)
print(csv('gates',w).query("cell.str.contains('loss_confounded')",engine='python'))
for key,v in audit['few_event_gates'].items():
    if 'confounded' in key:
        assert v['n']==2000 and v['gate']['value']==0 and v['gate']['passed']
        close(v['gate']['ci_upper'],beta.ppf(.995,1,2000))
print('ledger hash',hashlib.sha256((w/'manifest.json').read_bytes()).hexdigest())
