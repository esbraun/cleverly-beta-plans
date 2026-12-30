import measure_six as m
from pathlib import Path
S=m.S
bad=[k for k in S.keys(m.SPEC) if not m.SPEC.fits_of(S.law.DESIGNS_BY_NAME[k[0]],k[2])]
print(len(bad),bad[:1])
def stub(*args,**kw):
    rows=m.pd.DataFrame()
    rows.attrs.update(lost=[],follow=[],cpu=[])
    return rows
S.key_rows=stub
root=Path("scratch/empty")
try:
    m._pilot_key(bad[0],"pilot","scaled",root)
    m.P._read(root/"pilot",bad[:1],"key.csv")
except Exception as e: print(type(e).__name__,str(e))
print(len(set(S.keys(m.SPEC))-set(bad)))
