import numpy as np,pandas as pd
from tests.studies import few_cluster_moments as fm,few_cluster_sequential as seq
from tests.studies import few_cluster_longitudinal_pilot as pilot
from cleverly import _longitudinal_floors as L, _inference_status as S
H='ltmle_in_sample'
d=(1,2,'censored','end')
L.ENTRY_RAISES+=((H,d,'rule_mean',40),)
print('raised mean, identity',L.ENTRY_RAISES[-1][-1],S._model_floor(H,d,'msm_identity',6))
arms=(fm.POSITIVE_ARM,fm.CONTROL_ARM)
def moments(n,iid,drop=False):
    e=np.repeat(np.random.default_rng(385).choice([-1.,1.],n//2),2)
    e[1::2]*=-1
    x=pd.DataFrame(dict(cell='a',estimate=e,truth=0.,replicate=np.arange(n)))
    for arm,se in zip(arms,(1.,iid)):
        for key,val in zip(fm.ARM_FIELDS,[se,0,1,0,2.]):
            x[key+'__'+arm]=val
        if drop:
            x.loc[0,'withheld__'+arm]=1
            x.loc[0,'covered__'+arm]=0
    return fm.moments(x,arms=arms,audit=n).iloc[0].to_dict()
for drop in (False,True):
    row=moments(400,[1.2]+[.699]*399,drop)
    ratio=fm.paired_ratio(row,.95).ratio
    cells=pd.DataFrame(dict(family=H,kind='rule_mean',design='k2_l2_none_survival',
       estimand='r',sizes='equal40',fit=H+'_known',clusters=list(range(6,21))+[30,39],paired_ratio=[ratio]+[.65]*16))
    license=bool(pilot.licensing_table(cells).licensed.iloc[0])
    print(drop,round(ratio,6),license,
        [seq.decide(moments(n,.85),look=n,lost=0,licensed=license).decision
         for n in seq.LOOKS])
