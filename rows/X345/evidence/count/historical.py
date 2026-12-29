"""Independent seed checks for historical records. Never use old settings for today's freeze."""
from point import *
from tests.studies import working_model_few_events as study,working_model_few_events_properties as prop
from tests.studies import adaptive_tmle_selective as sel
from tests.studies.evidence.seeds import stream_seed
from tests.studies.outcome_floor_targeting_law import FIXED
def save(name,data):
    (D/(name+'.json')).write_text(json.dumps(data,default=str,indent=1),newline='\n')
    print(name,str(data)[:400],flush=True)
old=pd.read_parquet(study.STUDY.artifacts/'property-replicates.parquet',filters=[('replicate','<',3)]).set_index(['cell','replicate'])
for name in ['ltmle_group','cost_12','score_slope','score_spread']:
    path=D/(name+'.json')
    if path.exists():continue
    cell=study.CELLS[name]
    tests=[]
    for i in range(3):
        record=old.loc[(name+'__V__kept',i)]
        a=int(record.fit_attempts)-1
        f=study.laws.draw(cell.law,study.sample_rng(name,i,a))
        def read():
            result=study.laws.fit(cell.law,f)
            e=study.laws.estimates(cell.law,result)['V']
            return [float(e.psi),e.inference,getattr(e.support,'label',None),bool(e.supplies_inference)]
        try:
            now=read()
            if name in ('ltmle_group','cost_12'):
                engine=study.laws.LTMLE
                study.laws.LTMLE=functools.partial(engine,alpha=FIXED)
                try:past=read()
                finally:study.laws.LTMLE=engine
            else:past=now
            tests.append([i,a,record.estimate,now,past,abs(record.estimate-past[0])])
        except Exception as ex:tests.append([i,a,type(ex).__name__])
    save(name,tests)
r=sel.STUDY
x=pd.read_parquet(r.artifacts/'replicates.parquet',filters=[('replicate','<',3)])
print('stored',list(x))
if 'control_estimate' in x:
    checks=[]
    for row in x.itertuples():
        f,_=sel.draw_scenario(row.scenario,row.n,row.replicate)
        cell=sel.CELLS[row.scenario]
        law=sel.laws.LAWS[cell.law]
        main=sel.Cell(cell.law,cell.estimand,form=cell.form,population=cell.population,learners='main_terms')
        e=sel.laws.fit_trial(f,law,form=cell.form,population=cell.population,seed=stream_seed(r,'fold_partition',row.scenario,row.replicate),learners=sel.base._learners(main,law)).estimate
        checks.append([row.scenario,row.replicate,e.psi,row.control_estimate,abs(e.psi-row.control_estimate)])
    save('k6',checks)
