import warnings, pandas as pd
from tests.studies import mtp_policy_variance_properties as m
rows = m.generate_property_rows(n_jobs=2, budget=3)
rows.to_parquet('/tmp/claude-0/-home-user/7c2c8055-5333-5b85-a373-0ddf82d6abdb/scratchpad/fix5-design-review/smoke_rows.parquet')
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    s = m.summarize_properties(rows)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300)
print(s[['property','cell','role','replicates','passed','property_passed','reading','follow_up_trigger']].to_string())
