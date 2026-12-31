"""Build a pytest response file from failure summaries, preserving spaces in node IDs."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
for name in sys.argv[1:]:
    log=Path("tmp",name+".txt").read_text(encoding="utf8",errors="replace")
    ids=[]
    for line in log.splitlines():
        if line.startswith(("FAILED tests/","ERROR tests/")):
            ids.append(line.split(" ",1)[1].split(" - ",1)[0].removesuffix("@ipsi_binary_surface]"))
    (here/(name+"-failed.txt")).write_text("".join(x+"\n" for x in ids),encoding="utf8",newline="\n")
    print(name,len(ids))

