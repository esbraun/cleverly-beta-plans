"""Run at the workspace root. Scratch changes are confined to tmp and in-memory copies."""
from dataclasses import replace
import json
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from tests.unit import test_few_cluster_point_estimands_record as rec
from tests.unit import test_method_evidence as te
from tests.studies import few_cluster_point_estimands as study

slug = 'few-cluster-point-estimands'
original = te.STUDY_BY_SLUG[slug]
d = original.artifacts
tmp = Path('tmp/repair392').resolve()
tmp.mkdir(exist_ok=True)
def check(label, operation):
    try:
        operation()
    except AssertionError as err:
        print(label, 'REJECTED', str(err)[:90])
    else:
        print(label, 'accepted')

manifest = tmp/'manifest.json'
def artifact(self, name):
    return manifest if name == 'manifest.json' else d/name
tests = te.TestArtifacts()
provenance = tests.test_targeted_composites_attribute_carried_and_replaced_evidence
hashes = tests.test_the_manifest_hashes_every_published_result
with patch.object(type(original), 'artifact', artifact):
    for label in ('baseline','mode','selection','baseline source','replacement source','analysis source','module','bound'):
        m = json.loads((d/manifest.name).read_bytes())
        c = m['composite']
        if label == 'mode': del m['generation_mode']
        if label == 'selection': next(iter(c['selection'].values()))[-3] = '100'
        if label == 'baseline source': c['baseline']['manifest']['generated_with']['subject']['cleverly_commit'] = '0'*40
        if label == 'replacement source': c['replacement']['subject']['cleverly_commit'] = '0'*40
        if label == 'analysis source': c['analysis']['source']['subject']['cleverly_commit'] = '0'*40
        if label == 'module': c['replacement']['modules'][next(iter(c['replacement']['modules']))] = '0'*64
        if label == 'bound': del m['configuration']['property_failure_bound']
        manifest.write_text(json.dumps(m), encoding='utf8')
        check(label, lambda: provenance(original))
        if label in ('baseline','bound'): check('hash '+label, lambda: hashes(original))
name = study.PROPERTY_TIMING
frame = study._table(d/name)
for delta in (0,1):
    frame.loc[frame.index[~study._ratio_rows(frame)][0],'cpu_seconds'] += delta
    def validate():
        assert study.replaced_row_findings(name,frame) == []
    check('retained CPU +'+str(delta),validate)

cols = 'property cell role passed property_passed clusters requested_draws shown_draws withheld_draws all_draw_coverage shown_coverage all_draw_ci_lower all_draw_ci_upper bias_equivalent paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split()
s = pd.read_csv(d/'properties.csv',usecols=cols,float_precision='round_trip')
mom = pd.read_parquet(d/'property-moments.parquet',use_threads=False)
row = 'tmle_stacked_known-projection_log_ratio-log_crr_projection[W1]__unequal_share__j9__t_reference'
i,j = [s.index[s.cell==key].item() for key in (row,row.replace('unequal_share','equal10'))]
assert not s.at[i,'passed'] and s.at[j,'passed'] and s.at[i,'withheld_draws']==423
for label in ('baseline','424','0.99','swap'):
    frame = s.copy()
    if label=='424': frame.at[i,'withheld_draws']=424
    if label=='0.99': frame.at[i,'all_draw_ci_upper']=.99
    if label=='swap':
        for col in ['passed','property_passed']:
            frame.loc[[i,j],col]=[True,False]
    cells = rec.cells.__wrapped__(mom,frame)
    check(label,lambda:rec.test_every_interval_verdict_follows_from_the_moments(cells))
target = tmp/(slug+'.md')
study_copy = replace(original,document=str(target))
src = original.document_path.read_text(encoding='utf8')
read = pd.read_csv
def narrow(path,*args,**kw):
    if str(path).endswith('properties.csv'):
        return s.copy()
    return read(path,*args,**kw)
def page():
    te.test_the_partial_rerun_tables_track_the_record()
    te.TestTheQuotedMeasurements().test_every_quoted_value_is_the_one_the_generator_writes(study_copy)
    for block in ('properties','accuracy'):
        te.TestThePublishedTestTables().test_the_published_table_is_the_one_its_results_render(study_copy,block)
with patch.dict(te.STUDY_BY_SLUG,{slug:study_copy}),patch.object(pd,'read_csv',narrow):
    for label,old,new in [('baseline','',''),('count','17 of 252','16 of 252'),
        ('limit','0.905 | 0.918','0.906 | 0.918'),('verdict','from its entry up passes','from its entry up fails'),
        ('family','10 for the stacked fit','10 for the fold-evaluated fit'),
        ('header','| in-sample fit | stacked fit |','| in-sample fit | fold-evaluated fit |')]:
        assert old in src
        target.write_text(src.replace(old,new,1),encoding='utf8',newline='\n')
        check(label,page)
