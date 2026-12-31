from schema import *
from tests.unit import test_method_evidence as test
from dataclasses import replace
import warnings
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
slug='few-cluster-point-estimands'
original=test.STUDY_BY_SLUG[slug]
src=original.document_path.read_text(encoding='utf8')
target=Path(__file__).with_name(slug+'.md')
study=replace(original,document=str(target.resolve()))
real=pd.read_csv
def selected(path,*args,**kw):
    if str(path).endswith("properties.csv"):
        kw.update(usecols='property cell role passed property_passed clusters shown_draws all_draw_ci_lower bias_equivalent paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split(),float_precision='round_trip')
    return real(path,*args,**kw)
pd.read_csv=selected
tables=test.TestThePublishedTestTables()
measured=test.TestTheQuotedMeasurements()
grid=test.TestTheMethodEvidenceGrid()
for col in test.COUNTED:grid.test_every_count_is_derived_from_the_committed_results(original,col)
grid.test_the_headline_results_are_the_committed_ones(original)
print('grid OK',flush=True)
checks={'measured':lambda:measured.test_every_quoted_value_is_the_one_the_generator_writes(study),
        'properties':lambda:tables.test_the_published_table_is_the_one_its_results_render(study,'properties'),
        'accuracy':lambda:tables.test_the_published_table_is_the_one_its_results_render(study,'accuracy')}
for name,old,new in [
    ('baseline','',''),('count','38928','38929'),('limit','0.9000','0.9010'),('verdict','1.0183 | pass','1.0183 | fail'),
    ('key','tmle_stacked/log_crr_projection','tmle_stacked/log_crr_projeXtion'),
    ('red count','151 red cells','152 red cells'),('replacement count','0 | 48 |','0 | 47 |'),
    ('replacement limit','0.918 | 0.905','0.918 | 0.906'),('replacement verdict','every positive\nfrom its entry up passes','every positive\nfrom its entry up fails'),
    ('replacement name','the floor of the stacked fit','the floor of the fold-evaluated fit'),
    ('gate','miss, at least 0.90','miss, at least 0.91')]:
    assert old in src,old
    target.write_text(src.replace(old,new,1),encoding='utf8',newline='\n')
    failed=[]
    for check,fn in checks.items():
        try:fn()
        except AssertionError as e:
            if name=='baseline':raise
            failed.append(check)
    print(name,failed,flush=True)
target.write_text(src,encoding='utf8',newline='\n')
