"""Uncached replication of the mutations on complete C1 and C2 streams.
Uses the real test, design and property module. Restrict only data loading."""
from msm_cumulative_bound import *
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path('tmle/src').resolve())
from tests.unit import test_method_evidence as unit
from tests.studies.canonical_msm_cumulative_bound import STUDY
from dataclasses import replace
import itertools
subset=('C1','C2')
rows=pd.concat([f for k,f in itertools.islice(batches(),2)],ignore_index=True)
assert set(rows.cell)=={k+'__'+a for k in subset for a in ('bounded','open')}
unit.read_rows=lambda path:rows
t=unit.TestPublishedVerdicts()
for label,file,column,value in [
 ('baseline',None,None,None),
 ('first','gates','first','0'),
 ('required','gates','required','16000'),
 ('verdict','gates','verdict','red'),
 ('cell','properties','cell','C2__bounded'),
 ('passed','properties','passed','False'),
 ('property_passed','properties','property_passed','False'),
 ('unknown','properties','cell','Unknown__bounded')]:
    folder=Path('scratch/test_method_evidence_subset')/label
    folder.mkdir(parents=True,exist_ok=True)
    for name in ['gates','properties']:
        strings=(D/(name+'.csv')).read_text(encoding='utf8').splitlines()
        lines=[strings[0]]+[s for s in strings[1:] if s.split(',')[int(name=='properties')].split('__')[0] in subset]
        if file==name:
            fields=lines[1].split(',')
            fields[lines[0].split(',').index(column)]=value
            lines[1]=','.join(fields)
        (folder/(name+'.csv')).write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    study=replace(STUDY,artifacts=folder,property_cells={'msm_cumulative_bound':tuple(rows.cell.unique())})
    for check in [t.test_no_property_row_publishes_another_row_s_verdict,
                  t.test_the_summary_publishes_every_declared_cell_once]:
        try: check(study)
        except unit.pytest.skip.Exception as err:
            assert str(err)=='study declares no cross-fit overfitting cells'
            print(label,'no assertion before late skip')
        except AssertionError as err:
            if label=='baseline': raise
            print(label,check.__name__[:13],'RED',str(err)[:85])
        else: print(label,check.__name__[:13],'green')
