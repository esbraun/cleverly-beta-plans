# each fix of 53582ce2 taken out alone; the build thread's own tests must fail. $1 = name
set -e  # WT: folder of worktrees, "fix" at the commit under test; VENV: the environment
D=$WT/m_$1; rm -rf $D; mkdir $D; cp -r $WT/fix/src $WT/fix/tests $WT/fix/pyproject.toml $D/; [ -f $WT/fix/conftest.py ] && cp $WT/fix/conftest.py $D/; cd $D; rm tests/unit/test_unseen_history_review.py
$VENV/bin/python - $1 <<'P'
import sys
def sub(p,a,b):
    s=open(p).read(); assert s.count(a)==1,(a,s.count(a)); open(p,'w').write(s.replace(a,b))
u="src/cleverly/longitudinal/unseen_history.py"; e="src/cleverly/longitudinal/estimator.py"
if sys.argv[1]=="b1": sub(u,"        if not own:\n","        if not any(visit.node.share > 0.0 for visit in own):\n")
if sys.argv[1]=="b2": sub(e,"with_status_of(p, out[p.name]) for p","p for p")
if sys.argv[1]=="m1": sub(u,"    out[read & ~known] = np.nan\n","")
P
PYTHONPATH=src $VENV/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_unseen_history_status.py tests/unit/test_unseen_history_share.py 2>&1 | grep -E "^FAILED|passed|failed" | grep -v "comparison" | sed "s/^/$1 /"; rm -rf $D
