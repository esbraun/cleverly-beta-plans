"""Independent recount from the raw head captures: own rule, no library import."""
import gzip,json,glob,collections
p='census/rows/X316/width-census/'
TOL=1e-9
OLD=[(15,432.61,'events',2),(23,164,'events',3),(15,448,'plan_rows',2),(23,348,'plan_rows',3)]
def old(r): return any(r['unit']==u and r['visit']>=v and r['columns']<=c and r['units']>=m*(1-TOL) for c,m,u,v in OLD)
def new(r,t,plans):
    return (t['statistic']=='difference' and t['visit']==3 and t['cause']==0 and t['regimens'] in (['2','0'],['0','2'])
      and r['visit']==3 and r['horizon']==3 and r['fitted_horizon']==3 and not r['shared'] and r['role']=='outcome' and r['cause'] is None and r['unread'] is None and not r['lower_bound']
      and str(r['plan']) in t['regimens'] and 0<r['columns']<=31 and r['units']>={'plan_rows':348,'events':164}[r['unit']]*(1-TOL))
tot=collections.Counter(); fails=[]; other=collections.Counter(); widths=collections.Counter(); mins={}
fix=json.load(gzip.open('/home/user/x316-wt/tests/studies/g14_views.json.gz'))
fv,fr=fix; mism=0; before_lab=collections.Counter()
for i in range(1600):
    d=json.load(gzip.open(f'{p}shard-head-{1+i%6:04d}/{i:04d}.json.gz'))['value']['capture']
    b=json.load(gzip.open(f'{p}shard-base-{1+i%6:04d}/{i:04d}.json.gz'))['value']['capture']
    cat=d['catalog']
    if cat!=fr[i]['catalog'] or [r['columns'] for r in b['catalog']]!=fr[i]['old'] : mism+=1
    if [r['units'] for r in b['catalog']]!=[r['units'] for r in cat]: mism+=1
    nd={(n['plan'],n['horizon'],n['visit']):n for n in d['nodes']}
    for r in cat:
        n=nd[r['plan'],r['horizon'],r['visit']]
        want=n['plan_rows'] if r['unit']=='plan_rows' else 4*min(n['events'],n['plan_rows']-n['events'])
        if abs(want-r['units'])>1e-6*max(1,want): tot['unit_mismatch']+=1
    for ph in ('report','repeat'):
        for name,v in d['views'][ph].items():
            t=v['target']; reads=[cat[j] for j in v['reads']]
            past=[r for r in reads if r['columns']/r['units']>.02*(1+TOL)]
            was=v['before']['label']; before_lab[name,was]+=1
            P=was=='supported' and all(old(r) for r in past)
            A=was=='supported' and all(old(r) or new(r,t,v['plans']) for r in past)
            tot[ph,name,'P',P]+=1; tot[ph,name,'A',A]+=1
            if name=='ate_regimen[arm2 vs arm0 @ t=3]':
                bl=b['views'][ph][name]['after']['label']
                tot[ph,'base label',bl]+=1; tot[ph,'agrees base',(bl=='supported')==A]+=1; tot[ph,'P agrees captured head',(v['after']['label']=='supported')==P]+=1
                if ph=='report':
                    if not A: fails.append(i)
                    for r in reads:
                        if r['visit']==3:
                            widths[r['columns']]+=1
                            if A: k=(r['plan'],r['unit']); mins[k]=min(mins.get(k,1e9),r['units'])
for k,v in sorted(tot.items(),key=str):
    if not(k[-1] is False and k[0] in('report','repeat') and k[1]!='ate_regimen[arm2 vs arm0 @ t=3]'): print(k,v)
print('fails',fails,'widths',widths,'mins',mins,'fixture mismatches',mism)
print({k:v for k,v in before_lab.items() if k[1]=='supported'})
