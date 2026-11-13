import numpy as np, pandas as pd
from tests.studies import mtp_policy_variance_properties as m
from tests.studies import canonical_mtp_policy_variance as s
pilot=m.committed_pilot()
t=m.pass_table(pilot, m.REPLICATES, s.PRIMARY_REPLICATES)
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
print(t.to_string())
pos=t[t.role=='positive']; c=t[t.role=='control']
print('positive product (predictive)', pos.probability.prod())
print('control product', c.probability.prod(), 'n controls', len(c))
print(c.sort_values('probability').head(10).to_string())
fp=m.floor_control_power(0.60); print(fp.to_string())
print('probe5 floor ctrl product', fp.power.prod())
