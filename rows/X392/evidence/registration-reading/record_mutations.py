from schema import *
import warnings,sys
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
from tests.unit import test_few_cluster_point_estimands_record as rec
from cleverly import _inference_status as status
from tests.studies import few_cluster_point_estimands as study
cols='property cell role passed property_passed clusters replicates requested_draws shown_draws withheld_draws failed_replicates all_draw_coverage coverage all_draw_ci_lower all_draw_ci_upper bias bias_ci_lower bias_ci_upper empirical_se bias_equivalent se_ratio_ci_upper paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split()
s=read(d,'properties',cols)
m=pd.read_parquet(d/'property-moments.parquet',use_threads=False)
cells=rec.cells.__wrapped__(m,s)
def check(label,fn,*args):
    print(label,flush=True)
    fn(*args)
for fn in (rec.test_the_package_tables_are_the_largest_reading,rec.test_the_magnitude_bounds_are_the_pilots,rec.test_the_rerun_raises_the_named_entries_alone,rec.test_the_screen_on_later_code_reads_every_cell_it_judges):
    check(fn.__name__,fn)
for fn in (rec.test_the_accounting_lost_fits_are_the_moments,rec.test_coverage_and_bias_recompute_from_the_moments,rec.test_the_delta_ends_agree_with_the_committed_bootstrap):
    check(fn.__name__,fn,cells)
floor=rec.test_the_floor_table_recomputes_and_every_red_is_owned
entry=rec.test_every_red_from_the_package_entry_up_is_an_unlicensed_control
for fn in (floor,entry):check(fn.__name__,fn,s)
print('baseline passed',flush=True)
row='tmle_stacked_known-projection_log_ratio-log_crr_projection[W1]__unequal_share__j9'
for k,new in [('pos_shown_draws',7576),('pos_all_draw_ci_lower',.91),('pos_withheld_draws',424),('pos_all_draw_ci_upper',.99)]:
    copy=cells.copy()
    print(k,copy.at[row,k],new,flush=True)
    copy.at[row,k]=new
    try:rec.test_coverage_and_bias_recompute_from_the_moments(copy.loc[[row]])
    except AssertionError:print('caught',flush=True)
    else:print('survived',flush=True)
idx=s.index[s.cell==row+'__t_reference'].item()
for k in ('cell','passed','swap'):
    copy=s.copy()
    if k=='cell':copy.at[idx,'cell']=row+'__t_bad'
    else:
        copy.loc[idx,['passed','property_passed']]=True
        if k=='swap':
            j=s.index[s.cell==row.replace('unequal_share','equal10')+'__t_reference'].item()
            assert s.at[j,'passed']
            copy.loc[j,['passed','property_passed']]=False
    for fn in ([floor,entry] if k=='swap' else [floor]):
        try:fn(copy)
        except (KeyError,AssertionError,ValueError) as e:print(k,fn.__name__,'caught',type(e).__name__,flush=True)
        else:print(k,fn.__name__,'survived',flush=True)

