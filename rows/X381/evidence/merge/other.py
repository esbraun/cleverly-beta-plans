"""Use the build's non-assessment comparisons, excluding only absent optional map fields."""
from pathlib import Path
file=Path(__file__).resolve().parent.parent/'build/bits.py'
s=file.read_text().replace("f.name=='rows'","f.name in ('rows','design_curve')").replace("assert getattr(self,'rows',None) is None","assert getattr(self,'rows',None) is getattr(self,'design_curve',None) is None")
exec(compile(s,str(file),'exec'),{'__file__':str(file)})
