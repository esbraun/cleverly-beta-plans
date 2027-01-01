"""Run separately in each tree. Compare fingerprints of the full recomputation."""
import hashlib,sys
import pandas as pd
from tests.studies import learned_rule_fold_covariance_properties as f,learned_rule_optimal_regret_properties as r
from tests.studies.evidence import property_failures as pf,performance,document
from tests.studies.evidence.claims import load
# Reuse only identical bootstrap inputs on the second pass.
from tests.studies.evidence import property_verdicts as pv
raw=pv.ratio_intervals
memo={}
def cached(group,**kw):
    key=(tuple(kw.items()),hashlib.sha256(group[["estimate","truth","std_error"]].to_numpy().tobytes()).digest())
    if key not in memo:
        memo[key]=raw(group,**kw)
    return memo[key]
pv.ratio_intervals=cached

def digest(frame):
    return hashlib.sha256(frame.to_csv(index=False,float_format="%.17g").encode()).hexdigest()

for m in (r,f):
    rec=m.STUDY
    data=load(rec)
    rows=data["property_replicates"]
    primary=data["replicates"]
    a=performance.independent_performance_tests(primary,record=rec,n_jobs=1)
    pd.testing.assert_frame_equal(a,data["performance"],check_dtype=False,atol=1e-12)
    print(rec.slug,"performance",digest(a))
    original=m.summarize_properties(rows)
    saved=data["properties"]
    print("summary",digest(original))
    pd.testing.assert_frame_equal(original,saved,check_dtype=False,atol=1e-12)
    print("historical pages",hashlib.sha256(str((document.accuracy_table(rec,data),document.property_table(rec,data))).encode()).hexdigest())
    for zero in [False,True]:
        summary=m.summarize_properties(rows.assign(withheld=0)) if zero else original
        pd.testing.assert_frame_equal(summary[original.columns],original,check_exact=True)
        if zero and len(sys.argv)>1:
            assert summary.withheld_count.eq(0).all()
        for table in [saved,summary]:
            ctx=pf.Context(rec,rows,table)
            checks=pd.concat([pf.rule_verdicts(rule,table,ctx) for rule in m.PROPERTY_RULES])
            joined=checks.merge(table,on=["property","cell"],suffixes=("_rule",""),validate="1:1")
            assert len(joined)==(table.role!="diagnostic").sum()
            for field in ("passed","property_passed"):
                assert joined[field].eq(joined[field+"_rule"]).all()
            for _,row in joined.iterrows():
                args=[row.property,row.cell] if m is f else [row.property]
                assert m.row_passes(*args,row)==row.passed
            print("zero",zero,"gates",len(joined),digest(checks))
