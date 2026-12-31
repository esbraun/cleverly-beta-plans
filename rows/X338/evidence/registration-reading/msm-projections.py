"""Independent accounting for rule, gate prose, first qualifying draws and examples."""
from msm_cumulative_bound import *
from scipy.stats import beta,binom
from collections import Counter
rr=csv('readings').set_index(['stream','group','part'])
gg=csv('gates').set_index(['stream','gate'])
records=[json.loads(line) for line in (P/'probes/public.ndjson').read_text().splitlines()]
terms=[(key,v) for row in records for key,v in row['terms'].items()]
losses=Counter(key for key,v in terms if v['shown'] and v['T2'] and not(v['R']<.95 and v['H']>=.65))
print('exploratory',len(terms),losses)
assert sum(losses.values())==44 and len(terms)==600
for l in (P/'probes/joint.md').read_text(encoding='utf8').splitlines():
    if l.startswith(('|C7|inW|','|E1|dose|','|rare|always|')): print(l)
for k,c in streams.items():
    for spec in c['gates']:
        a=gg.loc[k,spec['gate']]
        base=k[0]
        if a.group=='all':
            n={'E1':30000,'E2':30000,'Mix':80000}.get(k,16000)
            first_required=15872 if n==16000 else (
                dict(shown=29000,caught=12000,added=27000)[a.event] if k=='Mix'
                else dict(shown=12000,caught=4500)[a.event])
            numerator=rr.loc[k,a.event,'all'].draws
            assert (a.eligible,a.quota,a.required,a['first'],a.hits)==(n,n,first_required,numerator,numerator)
            null=.99 if n==16000 else None
        else:
            if k=='Mix': n,null=(27000 if a.group=='added' else 29000),.90
            elif base=='E': n,null=12000,(.925 if a.arm=='open' else .90)
            else: n,null=15000,{'miss':.105,'retained':.985}.get(a.event,.925)
            all_rows=rr.loc[k,a.group,'all']
            row=rr.loc[k,a.group,f'first {n}']
            hits=lambda x: {'hit':x.bounded_hits,'reference':x.open_hits,'miss':x.draws-x.bounded_hits,'retained':x.draws-x.lost}[a.event]
            assert a.eligible==all_rows.draws and a.hits==hits(all_rows)
            assert a.quota==row.draws==n and a['first']==hits(row)
        assert null==spec['excluded_rate']
        if null is not None:
            assert binom.sf(a.required-1,n,null)<=.005<binom.sf(a.required-2,n,null)
            assert beta.ppf(.005,a['first'],n-a['first']+1)>null
        if base=='E' or k in ['Mix','O']:
            print(k,spec['gate'],a['first'],n,a.required, beta.ppf(.005,a['first'],n-a['first']+1))
print('harm shown')
selected=rr.loc[[(k,'shown','all') for k in ('C1','C2','I8')]].sum()
print(selected[['draws','bounded_hits','open_hits','both','lost','gained']])
print('control withholding range in fitted draws')
x=gg.reset_index()
x=x[x.stream.str.match('^(C|I)') & (x.gate=='withheld')]
print(x.hits.sum(),x.eligible.sum(),x.rate.min(),x.rate.max())
print('cost near cuts')
for k in ['E1','E2','Mix']:
    hide=rr.loc[k,'caught','all']
    show=rr.loc[k,'shown','all']
    print(k,hide.draws/(hide.draws+show.draws),hide.bounded_hits,hide.draws-hide.bounded_hits,
          'coverage loss, withheld and shown',hide.net_loss,show.net_loss)
print('control before and after clipping')
for k in ['C1','C2','I8']:
    q=rr.loc[k,'shown','all']
    print(k,q.draws/16000,(q.draws-q.bounded_hits)/16000)
print('Rare conditional and joint')
z=rr.loc['Rare','shown','all']
print(z.draws/3979,z.bounded_hits/4000,(z.draws-z.bounded_hits)/4000,z.draws/4000)
print('O upper rate',beta.ppf(.995,30,15000-29))
print('O share chargeable',1/80000,'worst gross',1/16000)
