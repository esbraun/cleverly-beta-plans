from tests.studies.evidence import document
from tests.studies.evidence.claims import load
from tests.studies import learned_rule_fold_covariance as f,learned_rule_optimal_regret as r
from hashlib import sha256
from pathlib import Path
for m in (f,r):
    rec=m.STUDY
    data=load(rec)
    tables=document.accuracy_table(rec,data),document.property_table(rec,data)
    digest=sha256(str(tables).encode()).hexdigest()
    assert digest in Path(__file__).with_name("replay.txt").read_text()
    data["harness"]["withheld"]=0
    print(rec.slug,document.accuracy_table(rec,data)[-1])
    t=data["properties"]
    t["withheld_count"]=0
    t["shown_replicates"]=t.replicates
    t["shown_ci_lower"]=t.coverage_ci_lower
    t["shown_ci_upper"]=t.coverage_ci_upper
    t["shown_coverage"]=t.coverage
    t["shown_se_ratio"]=t.se_ratio
    t.loc[0,"failed_replicates"]=1
    output=document.property_table(rec,data)
    assert any("per request" in line for line in output)
    print(len(output)-2,"property rows")
