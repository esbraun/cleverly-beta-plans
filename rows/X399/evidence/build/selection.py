from pathlib import Path
from tests.tiers import tier_of
root=Path(__file__).parent
ran=set((root/'selected.txt').read_text().splitlines())
for row in (root/'inventory.txt').read_text().splitlines():
    category,file,_=row.split()
    if file not in ran and tier_of(Path(file))!="static":
        print(category,file)
