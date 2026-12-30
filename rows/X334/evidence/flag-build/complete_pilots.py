"""Continue only the two unregistered pilot streams to the counts in section 5."""
import csv
import pandas as pd
from pilots import out,generate
for kind,n in (("half_a",738),("none_a",1000)):
    target=out/(kind+str(n)+".csv")
    target.write_bytes((out/(kind+"400.csv")).read_bytes())
    with target.open("a",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        for i in range(400,n):
            w.writerows(generate(kind,i))
            if i%100==0:print(kind,i);f.flush()
    data=pd.read_csv(target)
    assert list(data.rep)==list(range(n))
    print(kind,len(data),data.flag.sum(),data.flag.mean(),data.cover.mean(),data[data.flag==0].cover.mean())
