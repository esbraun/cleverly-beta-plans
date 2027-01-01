from pathlib import Path
import re
plan=Path(__file__).parents[2].joinpath("plan.md").read_text()
files=re.findall(r"^    (\S+\.py) ([\d,]+)$",plan,re.M)
reads={}
for f,lines in files:
    src=Path("src/cleverly",f).read_text().splitlines()
    reads[f]=list(map(int,lines.split(",")))
    for n in reads[f]:
        assert "repeats" in src[n-1],(f,n,src[n-1])
print(len(files),sum(map(len,reads.values())))
