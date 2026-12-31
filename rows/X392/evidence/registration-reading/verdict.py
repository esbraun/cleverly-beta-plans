from schema import *
import warnings
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
from tests.unit import test_method_evidence as tests
from unittest.mock import patch
study=tests.STUDY_BY_SLUG['few-cluster-point-estimands']
art=tests.TestArtifacts()
checks=tests.TestPublishedVerdicts()
primary=pd.read_parquet(d/'replicates.parquet',use_threads=False)
art.test_the_subject_side_is_identified_rather_than_described(study)
art.test_published_summaries_are_recomputed_from_the_replication_rows(study,primary)
checks.test_the_bias_and_coverage_intervals_are_the_rows_own(study,primary)
checks.test_every_verdict_is_the_consequence_of_its_recorded_endpoints(study)
print('primary passed',flush=True)
for fn in (art.test_targeted_composites_attribute_carried_and_replaced_evidence,art.test_the_manifest_hashes_every_published_result):
    try:fn(study)
    except AssertionError as e:print(fn.__name__,'failed',str(e)[:90],flush=True)
    else:print(fn.__name__,'passed')
cols='property cell role passed property_passed replicates clusters failed_replicates requested_draws shown_draws withheld_draws all_draw_coverage all_draw_ci_lower all_draw_ci_upper coverage coverage_ci_lower coverage_ci_upper bias_equivalent bias_discriminated se_ratio_ci_lower se_ratio_ci_upper paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split()
s=read(d,'properties',cols)
row='tmle_stacked_known-projection_log_ratio-log_crr_projection[W1]__unequal_share__j9__t_reference'
idx=s.index[s.cell==row].item()
for k,new in [('baseline',None),('withheld_draws',424),('all_draw_ci_upper',.99),('passed',True),('cell',row+'X'),('swap',True)]:
    copy=s.copy()
    if k=='swap':
        j=s.index[s.cell==row.replace('unequal_share','equal10')].item()
        copy.loc[idx,['passed','property_passed']]=True
        copy.loc[j,['passed','property_passed']]=False
    elif k!='baseline':copy.at[idx,k]=new
    with patch.object(tests.property_verdicts,'read_property_table',return_value=copy):
        for fn in [checks.test_no_property_row_publishes_another_row_s_verdict,checks.test_the_summary_publishes_every_declared_cell_once]:
            try:fn(study)
            except tests.pytest.skip.Exception as err:print(k,fn.__name__,'skipped',str(err),flush=True)
            except AssertionError:
                if k=='baseline':raise
                print(k,fn.__name__,'caught',flush=True)
            else:print(k,fn.__name__,'passed',flush=True)
