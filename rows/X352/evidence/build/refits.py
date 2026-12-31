"""Replay keys available in the two audit extracts, or --full STUDY on a full tree."""
import csv,time,sys,warnings
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
from tests.studies import (stratified_tmle_properties as strata,mar_attributable_properties as mar,
    ctmle_oat_per_arm_parametric_extensions_properties as ext,missingness_tilt_inference as tilt,
    mediation_static_properties as static,mediation_incremental_properties as inc)
warnings.simplefilter('ignore')
here=Path(__file__).parent
budget='--budget' in sys.argv
full='--full' in sys.argv or budget
with (here/'gates.csv').open() as f:
    gates=list(csv.reader(f))
for slug,m in [('canonical-stratified-tmle',strata),('mar-attributable-tmle',mar),('ctmle-oat-per-arm-parametric-extensions',ext),('missingness-tilt-inference',tilt),('mediation-static',static),('mediation-incremental',inc)]:
    if full and not budget and slug!=sys.argv[-1]:continue
    folder=Path('tests/canonical/asymmetric-refit')/slug
    wanted={f'{family}/{cell}' for study,family,cell,*_ in gates if study.replace('_','-')==slug or (m==strata and study=='tmle3_stratified')}
    available=set()
    for name in ('scope','refits','settle'):
        path=folder/(name+'.csv')
        if path.exists():
            for x in csv.DictReader(path.open()):
                if x['group'] in wanted or x['group'].startswith('natural_course/par[gamma'):
                    available.add((x['group'],int(x['replicate'])))
    print(slug,'extract rows',len(available),flush=True)
    if not available and not full:continue
    if full and not budget:
        p=m.STUDY.artifacts/('replicates.parquet' if m==tilt else 'property-replicates.parquet')
        assert p.exists(),p.name
    t=time.process_time()
    if m==tilt:
        if budget:
            print('keys',m.STUDY.replicates,'projected CPU hours',m.STUDY.replicates*.546875/3600)
            continue
        counts={}
        for j in sorted({r for _,r in available}) if not full else range(m.STUDY.replicates):
            frame,truth=m.draw_scenario('natural_course',1000,j)
            table=m.tilt(m.fit(frame,'natural_course'),('par',)).to_frame()
            for x in table.to_dict('records'):
                v=truth[m.estimand_name('par',x['gamma'])]
                count=counts.setdefault(x['gamma'],[0,0,0])
                count[0]+=1
                count[1]+=int(x['interval_status']=='few_responders')
                count[2]+=int(x['ci_lower']<=v<=x['ci_upper'])
                print(j,x['gamma'],x['interval_status'],x['psi'],x['ci_lower'],x['ci_upper'],v,x['ci_lower']<=v<=x['ci_upper'])
        print('gamma: [total, withheld, covered]',counts)
        print('CPU seconds',time.process_time()-t)
        continue
    if m==ext:
        keys=((g.name,j,g.replicates) for g in m.GROUPS.values() for j in range(g.replicates))
    elif m in (static,inc):keys=m.payloads()
    else:keys=m._payloads()
    seen=set();n=0
    for k in keys:
        j=m._replicate_of(k) if m in (ext,static,inc) else k[0][2]
        if not full and j not in {r for _,r in available}:continue
        groups=set(m._cells_of(k))&wanted
        if not groups or not full and not any((g,j) in available for g in groups):continue
        if budget:
            n+=1
            seen.update(groups)
            continue
        rows=m._fit_replication(k,m._sample(k) if m==mar else m._draw(k)) if m in (mar,strata) else m._replication(k,m._draw(k))
        for x in rows:
            g=x['property']+'/'+x['cell']
            if g not in groups:continue
            seen.add((g,j))
            print(g,j,*[x.get(key) for key in ('estimate','std_error','covered','rejected')],flush=True)
    if budget:
        sec={strata:.453125,mar:.703125,ext:.6875,static:1.6094/5,inc:1.0781/5}[m]
        print('keys',n,'projected CPU hours',n*sec/3600,'unmatched',sorted(wanted-seen))
        continue
    print('unmatched extracts',sorted(available-seen)[:10],'CPU seconds',time.process_time()-t)
