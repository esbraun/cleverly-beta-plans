"""Summarize joined reruns after all commands exit. Preserve failure IDs."""
from pathlib import Path
def read(name):
    return Path(name+".log").read_text().strip().splitlines()
for name in ("vectorlint","v-ruff","v-impact","v-mut2","v-static","v-design","v-required","v-repaired", "v-constant","v-newbase"):
    print(name,read(name)[-1])
def failed(name):
    return sorted(line for line in read(name) if line.startswith("FAILED "))
for line in failed("v-static"):print(line)
assert failed("v-static")==failed("static")
assert failed("v-constant")==failed("constantbase")==failed("v-newbase")
print("Static failures unchanged. All X385 failed IDs and short summaries match both BASE runs.")
