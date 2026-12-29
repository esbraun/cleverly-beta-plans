"""Reproduce scope discrepancies at the pinned revision."""
from inventory import *
from tests.studies import score_assessment as sa, sparse_arm_support as sparse
from tests.studies import omitted_variable_bound_plugin as ov
for label in ('binary_logistic','multinomial_logistic'):
    f,_=ov.draw_from_seed(label,1000,345)
    print(label,'arms',f.A.nunique(),'distinct outcomes',f.Y.nunique())
for k in ('known_score_att','known_mechanism'):
    tags=json.loads((D/f'{k}.G.json').read_text())
    for row in tags:
        if 'p2' in row[4]:
            print(k,row[1],row[2],[x for x in row[5] if 'att' in x or 'atc' in x])
f,_=sa.draw_scenario('paired_2k',2000,0)
f.loc[f.A==0,'Y']=0
try:
    a=sa.fit_group(sa.PILOT_GROUP_BY_LABEL['paired_2k'],f,random_state=0)
    print('binary score',[(s,e.inference) for s,e in a['estimates'].items()])
except Exception as ex:print(type(ex).__name__,str(ex)[:140])
print('standalone',sparse.STUDY,'registry',any(json.loads(x.read_text())['slug']==sparse.STUDY for x in (D/'registry').glob('*.json')))
path=D/'standalone.json'
if not path.exists():
    hits=[]
    for i in range(sparse.R_REPORTED):
        f,_=sparse.laws.draw(sparse._arm3(.03),sparse.replicate_seeds('A3_ATT',i)[0])
        if (f.groupby('A').Y.nunique()==1).any():hits.append(i)
    path.write_text(json.dumps([sparse.R_REPORTED,hits]),newline='\n')
print('A3_ATT',path.read_text())
