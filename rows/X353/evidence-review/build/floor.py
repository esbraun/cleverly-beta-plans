import measure_six as m
from pathlib import Path
import pandas as pd
m.RECORD=Path('tmle')/m.RECORD
t=m.declare()
print(len(m.S.keys(m.SPEC)),len(m.active(t)),len(t))
print(t.groupby(['design','sizes']).gated.sum())
print(t[t.gated&~t.deferred].head().to_string(index=False))
print(m.seq.LOOKS)
print(m.K.STATE,m.K.LOOKS_FILE)
print([len(c) for c in m.required(t).values()])
