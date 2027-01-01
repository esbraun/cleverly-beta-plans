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
