"""Remove machine-specific paths, control codes and excess warning detail from saved console logs."""
import re
from pathlib import Path
here=Path(__file__).resolve().parent
workspace=Path.cwd()
for f in sorted(here.glob("*.txt")):
    data=f.read_text(encoding="utf8",errors="replace")
    data=re.sub(r"\x1b\[[0-9;]*m","",data)
    for prefix in [str(workspace),str(workspace.parent),str(Path.home())]:
        for form in (prefix,prefix.replace("\\","/"),prefix.replace("\\","\\\\")):
            data=re.sub(re.escape(form)+r"[\\/]+","",data,flags=re.I)
    data=re.sub(r"[a-zA-Z]:[\\/]+[^\n\"]*?[\\/](?=(?:Lib|lib|Scripts|site-packages|python\d*\.exe)[\\/\"])", "",data)
    if len(data.encode())>900000:
        data=data[:220000]+"\n[omitted middle of output]\n"+data[-220000:]
    data="\n".join(line.rstrip() for line in data.splitlines())+"\n"
    f.write_text(data,encoding="utf8",newline="\n")
    assert f.stat().st_size<1000000
    print(f.name, f.stat().st_size)
