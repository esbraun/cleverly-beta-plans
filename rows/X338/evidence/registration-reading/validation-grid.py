"""Audit of reported rates, denominators and clinical interpretation of the selection."""
from msm_cumulative_bound import *
from scipy.stats import beta
s=csv('summary').iloc[0]
primary=csv('performance-tests')
p=csv('properties').set_index('cell')
g=csv('gates')
r=csv('readings').set_index(['stream','group','part'])
terms=csv('terms').set_index(['stream','term'])
page=(E/'msm-cumulative-bound.md').read_text(encoding='utf8')
grid=next(line for line in (E/'validation-grid.md').read_text(encoding='utf8').splitlines() if 'msm-cumulative-bound.md' in line)
method=(E.parent/'msm-projections.md').read_text(encoding='utf8').split('### Limits of the clipping decision')[1].split('## Coefficients')[0]
gated=p.role=='positive'
vals={'replicates':s.replicates,'n':s.n,'max_standardized_bias':abs(s.standardized_bias),
      'min_coverage':s.coverage,'independent_tests_total':len(primary),
      'independent_tests_passed':primary.passed.sum(),'property_cells_total':gated.sum(),
      'property_cells_passed':p.passed[gated].sum(),'property_cells_reported':sum(~gated),
      'subject_failures':conf['replicates']-s.replicates}
for key,num in vals.items():
    word=str(int(num)) if int(num)==num else f'{num:.4f}'
    assert f'| `{key}` | {word} |' in page,key
assert f'{len(g)} gates pass' in page and g.verdict.eq('pass').all()
assert f'{gated.sum()}/{gated.sum()} cells with a verdict pass, and {sum(~gated)} cells' in grid
assert f'{s.replicates} replications x n={s.n:,}' in grid and f'{s.coverage:.4f}' in grid and f'{abs(s.standardized_bias):.4f}' in grid
assert conf['rule']==dict(ratio_below=.95,reach_at_least=.65) and conf['arms']['open']==[1e-6,1.]
assert conf['property_failure_bound']==0 and list(conf['failure_bound'].values())==[.01]
assert len(manifest['generated_with']['shards'])==8
print(vals)
def group(k,how='all',part='all'):return r.loc[k,how,part]
harm=[k for k in streams if k[0] in 'CI']
ordinary=['S1','S2','S3','S4','N1','N2','O']
def span(array,n): return f'{min(array):.{n}f} to {max(array):.{n}f}'
for keys,arm in [(harm,'bounded'),(harm,'open'),(ordinary,'bounded')]:
    value=span([group(k)[arm+'_coverage'] for k in keys],3)
    print(arm,keys,value)
    assert value in (method if arm=='bounded' and keys==harm else page)
assert span([p.loc[k+'__bounded','se_ratio'] for k in harm if k not in ('C8','I8')],2) in page
assert all(f'{p.loc[k+"__bounded","standardized_bias"]:.1f}' in page for k in ('C8','I8'))
assert all(group(k,'shown').draws==16000 for k in ordinary)
print('minimum withheld',min(group(k,'caught').draws/16000 for k in harm))
for k in harm:
    sh=group(k,'shown')
    print(k,'shown',sh.draws,'misses',sh.draws-sh.bounded_hits,'shared misses',sh.draws-sh.both-sh.gained-sh.lost)
for k in ('E1','E2','Mix'):
    for grp in ('caught','shown','added','reach_only'):
        a=group(k,grp)
        if a.draws:
            print(k,grp,'draws, hits, reference, loss, gain',int(a.draws),int(a.bounded_hits),int(a.open_hits),int(a.lost),int(a.gained),
                  'bounded, open, lower',a.bounded_coverage,a.open_coverage,beta.ppf(.005,a.bounded_hits,a.draws-a.bounded_hits+1))
        if grp=='caught' or (grp=='reach_only' and k=='E1'):
            assert f'{int(a.draws):,}' in page
            assert f'{a.bounded_coverage:.3f}' in page and f'{a.open_coverage:.3f}' in page
print('all terms in O',terms.loc['O'].sum().to_dict())
print('S1-S4 other losses',sum(terms.loc[k].interval_lost.sum() for k in ordinary[:4]))
print('O discordance',group('O').lost,group('O').gained)
print('open hidden',sum(group(k).draws-group(k).open_shown for k in streams))
for k in ['C8','I8','C9','O','Rare']:
    a=group(k)
    print(k,a.open_public_hits,a.open_shown,a.open_public_hits/a.open_shown,a.open_public_hits/a.draws)
for k in ['C7','C8','I8']:
    print(k,terms.loc[k,'node2:msm_regimen[1.0:W]'].to_dict())
for arm in ['bounded','open']:
    a=group('Rare')
    h=a[arm+'_hits']
    selected=group('Rare','shown')
    for val in [h/a.draws,h/4000,(h+21)/4000,selected[arm+'_coverage']]:
        assert f'{val:.3f}' in page
    print(arm,h,a.draws,h/a.draws,h/4000,(h+21)/4000,selected[arm+'_se_ratio'])
print('supported before',terms.supported_before.sum())
for k,f in batches(['cell','record_before_label','record_label','record_shown','record_other_covered','covered','record_other_low','record_low','record_other_high','record_high','record_status','record_eligible']):
    assert f.record_before_label.eq('experimental').all() and f.record_label.eq('experimental').all()
    z=f[f.record_shown==1]
    changes=(z.record_other_covered!=z.covered).sum()
    lims=((z.record_other_low!=z.record_low)|(z.record_other_high!=z.record_high)).sum()
    if changes or lims: print(k,'public vs diagnostic limits different',lims,'hit changes',changes)
    if k=='Rare':
        print(z.groupby(['cell','record_status']).covered.agg(['size','sum']))
    if f.record_eligible.eq(0).any(): print('before hidden',k,f[f.record_eligible==0].cell.value_counts().to_dict())
