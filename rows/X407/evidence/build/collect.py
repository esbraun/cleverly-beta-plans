"""Write portable evidence from the short logs and failure summaries under tmp."""
from collections import Counter
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
root = Path.cwd()
logs = Path("tmp")


def clean(text):
    text = text.replace("\\\\", "/").replace("\\", "/")
    return text.replace(root.as_posix()+"/","").replace("\ufffd","?")


def save(name, text):
    value = clean(text).rstrip()+"\n"
    assert len(value.encode("utf8")) < 1_000_000
    assert not re.search("[A-Za-z]:/Users/", value, re.I)
    (here/name).write_text(value,encoding="utf8",newline="\n")


for name in ("baseaudit","audited","basepairs","pairfinal","mutcheck","optcheck","studiesfinal","routesfinal",
             "extrafinal","guide","reference","impact2","example","selection2",
             "ruffcheck","ruffformat","mypycheck"):
    save(name+".txt",(logs/(name+".txt")).read_text(encoding="utf8"))

out = []
for name in ("red1","green","d1","heldred","static3","staticbase","near","nearbase","repair","site"):
    lines = (logs/(name+".txt")).read_text(encoding="utf8",errors="replace").strip().splitlines()
    out.append(name)
    errors=Counter(clean(line) for line in lines if line.startswith(("E   FileNotFoundError","E   ValueError","E   AssertionError: fit")))
    out.extend(f"{count} x {line}" for line,count in errors.items())
    out.extend(line for line in lines if line.startswith(("FAILED tests/","ERROR tests/")))
    out.extend([lines[-1],""])
for name,base in (("static3","staticbase"),("near","nearbase")):
    left,right=[sorted((here/(key+"-failed.txt")).read_text().splitlines()) for key in (name,base)]
    assert left==right and left
    out.append(f"{name} vs {base}: {len(left)} identical failure IDs")
save("checks.txt","\n".join(out))
print("\n".join(out[-2:]))
for file in here.iterdir():
    assert file.stat().st_size<1_000_000 and b"\r" not in file.read_bytes(),file.name
print("Evidence size and LF checks passed")

