"""Run in tmle or base, one selection at a time. Use -B and set PYTHONPATH first."""
from pathlib import Path
import os,sys,re
import cleverly,pytest
root=Path.cwd()
assert Path(cleverly.__file__).is_relative_to(root/'src')
print('tree',root.name,Path(cleverly.__file__).relative_to(root),flush=True)
e=Path(__file__).parent
name=sys.argv[1]
unit=Path('tests/unit')
def files(stems):
    return [str(unit/f'test_{s}.py') for s in stems.split()]
pattern=r'mtp[-_]policy[-_]variance|x334_(gates|driver|fits)|X334_MODULES|EXEMPT_STUDIES|interval_tables|test_one_wrong_fit|reported_tests\(|\b(publication|supplement|replay|compare|modules|CURRENT)\b|reviewed function|REVIEWED_FUNCTION'
if name=='near':
    found={p.as_posix():[str(i) for i,s in enumerate(p.read_text().splitlines(),1) if re.search(pattern,s)] for p in unit.glob('test_*.py')}
    (e/'policy-search.txt').write_text('\n'.join(p+':'+','.join(v) for p,v in sorted(found.items()) if v)+'\n',newline='\n')
slugs='correlated-contrast-interval,hazard-time-varying-multinode,mtp-policy-variance'
os.environ['PROPERTY_DIFFERENTIAL_SUBJECTS']=slugs
os.environ['GIT_NO_LAZY_FETCH']='1'
selections={
'static':['tests/unit'],
'reg':files('x334_registration')+['-v'],
'design':files('mtp_policy_variance_registration mtp_policy_variance_design x334_design hazard_time_varying_multinode_study_design correlated_contrast_interval_design study_provenance'),
'audits':files('asymmetric_audit interval_audit band_rerun')+['tests/canonical/property_differential.py','-k','test_the_screen_lists_every_registered_study_once or test_the_committed_plan_holds_against_the_tree or test_a_key_writes_the_reported_scenarios_its_study_owner_names or test_each_binding_witness_decides_its_clause or test_each_candidate_at_no_loss_reproduces_the_complete_case or test_each_clause_a_subject_uses_has_its_own_binding_witness or (mtp-policy-variance and not property_differential)'],
'near':files('support_rows support_dispositions policy_variance outcome_floor_targeting_design point_only_scenarios mtp_tail_size longitudinal_mixed_node_sites study_seed_roots recorded_before method_evidence_pages documentation_links fold_average_record correlated_contrast_interval hazard_time_varying_multinode')+sorted(str(p) for p in unit.glob('test_*memory*.py'))+['-k','not test_paired_studies_share_their_samples'],
'exempt':files('adaptive_nuisance_support continuous_longitudinal_design dose_response ep_contract learned_regimen_three_node_design learned_regimen_three_node_adaptive_design learned_regimen_ltmle_design learned_rule_ep_design'),
'last':['tests/unit/test_support_rows.py::TestCases::test_every_registered_study_is_row_evidence_or_exempt','tests/unit/test_support_dispositions.py::TestCommittedTable']
}
selections['last']+=['tests/unit/test_support_rows.py::TestCases::test_an_exempt_study_is_registered_named_by_no_row_and_has_a_reason']
selections['exempt']+=['-k','test_the_study_licenses_no_row_and_its_readings_are_limits or test_the_support_exemption_is_the_registered_one or test_the_measuring_study_is_registered_and_exempt_from_support_rows or test_every_measuring_study_is_registered or test_the_cells or test_the_support_row_is_declared_before_the_run or test_the_study_is_registered_and_no_row_cites_it']
selections['pages']=files('documentation_links method_evidence_pages x334_registration mtp_policy_variance_registration')+['-vv']
if name=='static':os.environ['CLEVERLY_TEST_TIER']='static'
args=selections.get(name,sys.argv[2:])
assert args
temp=Path('../tmp')/('policy-'+root.name+'-'+name)
assert not temp.exists()
args=['-q','--tb=short','-p','no:cacheprovider','--basetemp='+temp.as_posix(),*args]
print('pytest',*args,flush=True)
sys.exit(pytest.main(args))
