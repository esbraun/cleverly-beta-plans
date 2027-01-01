import ast,csv,json,re
from pathlib import Path
from time import process_time
root=Path('tmle/tests')
src=root/'studies'
reg=ast.parse((src/'evidence/registry.py').read_text())
fn=next(x for x in reg.body if getattr(x,'name','')=='registered')
names={x.id for x in fn.body[-1].value.elts}
print('registered',len(names))
for f in src.rglob('*.py'):
    s=f.read_text()
    if re.search(r'survival_model.{0,12}hazard',s) and re.search(r'\bmsm\b|working_model',s,re.I):
        print(f.name)
for study,keys in {
    'hazard_msm':(),
    'hazard_multinode':('msm',),
    'projection_thin_cells':('rows_hazard','rows_competing','dense_hazard'),
    'working_model_few_events':('hazard_dose','hazard_causes','loss_nodes','hazard_60_low','hazard_140','competing_200')
}.items():
    assert study.upper() in names
    folder=root/'canonical'/study
    print(study,json.loads((folder/'manifest.json').read_text())['configuration']['publication_policy'])
    for table,col in [('summary','scenario'),('properties','cell')]:
        rows=[x for x in csv.DictReader((folder/(table+'.csv')).open())
              if not keys or x[col].split('__')[0] in keys or
              (study=='hazard_multinode' and x[col].startswith('msm_'))]
        print(table,len(rows),sum(int(x['replicates']) for x in rows))
from guard import *
from tests.studies import working_model_few_events as few
warnings.simplefilter('ignore')
for j,key in enumerate(('hazard_dose','hazard_causes','loss_nodes')):
    law=few.CELLS[key].law
    for i in range(3):
        frame=few.laws.draw(law,np.random.default_rng([372889015,47,j,i,3]))
        pair=[]
        for walk in (h.walk_curve,fixed):
            start=process_time()
            with patch.object(h,'walk_curve',walk):
                r=few.laws.fit(law,frame)
            f=r.msm_fits[0].hazard
            pair.append((f.n_iter,f.converged,round(process_time()-start,2),list(r.estimates.values())))
        a,b=pair
        print(key,i,a[:3],b[:3],sum(x.inference!=y.inference for x,y in zip(a[3],b[3])),
              '%.3g'%max(abs(x.psi-y.psi)/x.plugin_std_error for x,y in zip(a[3],b[3]) if x.plugin_std_error>0))
