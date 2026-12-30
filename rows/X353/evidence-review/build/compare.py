from types import SimpleNamespace
from pathlib import Path
import measure_six as m
p=Path("scratch/check")
p.mkdir(exist_ok=True)
m.RECORD=p
m.pd.DataFrame({"gated":[True]}).to_csv(p/"gates.csv",index=False)
old=m.pd.DataFrame(dict(cell=["A","A"],look=[1000,2000],
    decision=[m.seq.OPEN,"pass"],se_bound=[1.3,1.1]))
old.to_parquet(p/"property-looks.parquet")
new=old.iloc[:1]
m.verdicts=lambda *_:(None,new)
m.compare(SimpleNamespace(output=p))
print(old.set_index(["cell","look"]).index.equals(new.set_index(["cell","look"]).index))
