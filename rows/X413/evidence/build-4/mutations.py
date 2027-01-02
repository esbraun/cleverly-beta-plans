"""Restore each source immediately after checking the mutation."""
from pathlib import Path
import subprocess
import sys
for path, old, new, test in [
    ("src/cleverly/estimators/iptw.py","bias_chances=np.column_stack([part.mechanism_initial[idx] for part in pieces])","bias_chances=limited","adaptive_limits_exclude_targeting"),
    ("src/cleverly/estimators/tmle.py",'group in ("mean", "att", "atc", "ipsi")','group in ("mean", "att", "atc")',"continuous_incremental_counts"),
    ("tests/studies/curve_levels_replay.py","with_width(before.support, wide, kind, interval, scope)","with_width(before.support, wide, kind, interval)","replay_checks_fit_scope"),
]:
    p = Path(path)
    s = p.read_text()
    assert s.count(old)==1, old
    try:
        p.write_text(s.replace(old,new))
        module = "g14_width" if "scope" in test else "cautions"
        result = subprocess.run([sys.executable,"-m","pytest","-q","--disable-warnings",f"tests/unit/test_{module}.py","-k",test],capture_output=True,text=True)
        print(test, result.returncode)
        print(*[line for line in result.stdout.splitlines() if line.startswith(("FAILED", "E   "))][:5],sep="\n")
        assert result.returncode==1
    finally:
        p.write_text(s)
