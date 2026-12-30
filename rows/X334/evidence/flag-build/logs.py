"""Normalize repository paths in scratch transcripts. Keep the original scratch files."""
from pathlib import Path
import re,sys
out=Path(__file__).parent
root=out.parents[4]
for name in sys.argv[1:]:
    f=root/"tmp"/(name+".log")
    s=f.read_text(encoding="utf8",errors="replace")
    s=s.replace(str(root).replace("\\","\\\\")+"\\\\","")
    for base in [str(root),root.as_posix()]:
        s=s.replace(base+"\\","").replace(base+"/","")
    s=s.replace(str(root.parent),"~").replace(root.parent.as_posix(),"~")
    s=re.sub(r"[A-Za-z]:[\\/]+Python313", "Python313",s)
    s=s.replace("C:/User...", "<truncated path>")
    s=re.sub(r"\x1b\[[0-9;]*m","",s)
    failures=sorted({line.split(" - ",1)[0].removeprefix("FAILED ").removeprefix("ERROR ") for line in s.splitlines() if line.startswith(("FAILED tests/","ERROR tests/"))})
    if failures:
        (out/(name+".failures")).write_text("\n".join(failures)+"\n",newline="\n")
    if len(s)>100000:
        s="\n".join(s.splitlines()[:2]+["Full failure IDs in companion .failures file where applicable."]+s.splitlines()[-4:])+"\n"
    (out/f.name).write_text(s,newline="\n")
    print(name,len(failures),s.splitlines()[-1][:160] if s else "(no output)")
