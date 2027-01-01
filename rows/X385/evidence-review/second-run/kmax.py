import warnings; warnings.filterwarnings('ignore')
import pandas as pd, worst as W
from scipy.stats import beta
from tests.studies.evidence import property_failures as pf
import tests.studies.learned_rule_ep as M, tests.studies.learned_rule_ep_properties as P
r=M.STUDY; A=r.artifacts
S=pd.read_csv(A/'properties.csv'); R=pf.summary_rows(P,pd.read_parquet(A/'property-replicates.parquet'))
f,c='interval_calibration','misspecified_limit__declared'
row=S[(S.property==f)&(S.cell==c)].iloc[0]; x=pf.cell_frame(R,f,c)
for k in (20,30,40,50,60,65,70,75,80,83): print(k,W.omit(r,P,x,S,row,k))
