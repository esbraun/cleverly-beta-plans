from pathlib import Path
p=Path(__file__).parent
before,after=[(p/f'{n}.txt').read_text().splitlines() for n in ('before','after')]
assert [x for x in before if ' shown ' in x]==[x for x in after if ' shown ' in x]
assert [i for i,(a,b) in enumerate(zip(before,after,strict=True)) if a!=b]==[6]
assert (p/'base.txt').read_bytes()==(p/'tmle.txt').read_bytes()
print(len((p/'tmle.txt').read_text().splitlines()),'digests identical. Six shown intervals with components identical. Only unpadded withheld SE moved.')
