"""Run from the parent of both worktrees."""
from pathlib import Path
import hashlib
for root in ("src","tests/studies"):
    def files(work):
        return {p.relative_to(work):hashlib.sha256(p.read_bytes()).digest()
                for p in (Path(work)/root).rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    old=files("base")
    assert files("tmle")==old
    print(root,len(old),"identical files")
p="tests/unit/test_missingness_tilt_targeted.py"
s=(Path("tmle")/p).read_bytes()
s=s.replace(b"# Unit-test seed above the study streams, with the row number in the low bits.\nTILT_TEST_SEED = 2**96 + 435\n",b"")
s=s.replace(b"study.draw_from_seed(study.IN_SAMPLE, 1000, TILT_TEST_SEED)",b"study.draw_scenario(study.IN_SAMPLE, 1000, 0)")
assert s==(Path("base")/p).read_bytes()
print("BASE test restored byte for byte by reversing only seed and two calls")
