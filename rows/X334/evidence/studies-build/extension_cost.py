"""Cost by fit set. Peaks are process high-water marks through the given set."""
from pathlib import Path
import pandas as pd
E=Path(__file__).resolve().parent
cost=pd.read_csv(E/'costs.csv')
print(cost.columns.tolist())
a=[]
for study,key,r,_,old,*rest in cost.itertuples(index=False,name=None):
    if study!='mtp-policy-variance' or 'boundar' in key:
        continue
    phase,k=key.split('-',1)
    label=('primary-' if phase=='primary' else 'property-')+k
    df=pd.read_parquet(E/f'extension-{label}.parquet')
    times=df.groupby('rep').seconds.first()
    assert set(times.index)==set(range(2,22)) and df.reps.eq(r).all()
    a.append(dict(phase=phase,cell=k,n=df['size'].max(),R=r,seconds=times.mean(),
                  sd=times.std(),old=old,hours=r*times.mean()/3600,
                  peak_MiB=df.peak.max()/2**20))
    pd.DataFrame(a).to_csv(E/'extension-cost.csv',index=False,lineterminator='\n')
df=pd.DataFrame(a)
print(df.round(3).to_string(index=False))
print(df.groupby('phase').hours.sum())
print('total updated',294.52+(df.hours-df.old).sum(),'peak MiB',df.peak_MiB.max())
a=[]
for row in pd.read_csv(E/'extension-time.csv').itertuples():
    df=pd.read_parquet(E/f'extension-{row.cell}.parquet')
    sec=df.groupby('rep').seconds.first()
    need=9000 if row.cell.endswith('tilt') else 1800
    a.append(dict(cell=row.cell,draws=len(sec),forecast=row.hours,hours=sec.sum()/3600,
                  seconds=sec.mean(),remaining=need-len(sec),remaining_hours=sec.mean()*(need-len(sec))/3600))
    pd.DataFrame(a).to_csv(E/'extension-budget.csv',index=False,lineterminator='\n')
print(pd.DataFrame(a).round(4).to_string(index=False))
print(pd.DataFrame(a).sum(numeric_only=True))
