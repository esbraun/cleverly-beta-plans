import pandas as pd,numpy as np
# mean over splits: the overstatement in the plan's own table, as a width; and T*T control on the study statistic
s=pd.read_csv("rows/X332/evidence/summary.csv"); x=s[s.method.str.contains("splits")]
print(x[["law","draws","need","added","covers_today","covers","se_ratio"]].to_string())
