"""Continue from the first refused fit with an allowed jackknife split on each tree."""
from pathlib import Path
file=Path(__file__).resolve().parent.parent/'build/bits.py'
s=file.read_text().replace("f.name=='rows'","f.name in ('rows','design_curve')")
s=s[:s.index('for case in p.CASES:')]+s[s.index("for variance in ('jackknife'"):]
s=s.replace('r.spread(r.THIN,variance)',"r.spread(r.THIN,variance,**({'n_folds':5} if variance=='jackknife' else {}))")
exec(compile(s,str(file),'exec'),{'__file__':str(file)})
