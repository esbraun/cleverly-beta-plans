cd /home/user/cleverly-tmle; mkdir -p /tmp/x419/m
i=0
run(){ # name, old, new
 d=/tmp/x419/m/$1; rm -rf $d; mkdir -p $d; git archive origin/codex/x419 src tests/unit tests/conftest.py tests/__init__.py conftest.py pyproject.toml 2>/dev/null | tar x -C $d || cp -r src pyproject.toml $d/; [ -d $d/tests ] || (tar c --exclude=tests/canonical tests | tar x -C $d)
 python3 - "$d/src/cleverly/estimators/tmle.py" "$2" "$3" <<'P'
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); a=s.index("def _warn_on_zero_arm_probability"); b=s.index("def _warn_on_positivity",a); t=s[a:b]; assert t.count(o)==1,(o,t.count(o)); open(p,"w").write(s[:a]+t.replace(o,n)+s[b:])
P
 echo "$1: $(cd $d; PYTHONPATH=$d/src:. OMP_NUM_THREADS=1 /tmp/venv/bin/python -m pytest -q -x -p no:cacheprovider tests/unit/test_zero_arm_probability.py 2>&1 | tail -2 | tr "\n" " ") [$(PYTHONPATH=$d/src /tmp/venv/bin/python -c 'import cleverly;print(cleverly.__file__)')]"; rm -rf $d; }
run total_all_rows 'int(used.sum())' 'data.n' &
run empty_cells_count $'if not rows.size:\n                        continue\n                    cells += 1' $'cells += 1\n                    if not rows.size:\n                        continue' &
run drop_cv_evaluation '(self._updates_by_fold or self.cv_evaluation)' 'self._updates_by_fold' &
wait
run drop_fold_updates '(self._updates_by_fold or self.cv_evaluation)' 'self.cv_evaluation' &
run two_phase_mask 'used &= np.asarray(data.two_phase.phase_two, dtype=bool)' 'pass' &
run arm_code 'data.arm_label(arm)' 'arm' &
wait
