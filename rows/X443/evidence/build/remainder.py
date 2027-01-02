from pathlib import Path
from tests.tiers import tier_of
root=Path(__file__).parent
selected=set((root/'selected.txt').read_text().splitlines())
all_files=set((root/'candidates.txt').read_text().splitlines())
for name in sorted(all_files-selected):
    if tier_of(Path(name))!="static":
        print(name)
