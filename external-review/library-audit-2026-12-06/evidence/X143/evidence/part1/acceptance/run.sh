#!/bin/bash
# X143 part 1 acceptance measurements (plan section 3). Sequential, unloaded, one BLAS thread.
set -u
S=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
PY=/home/user/cleverly-tmle/.venv/bin/python
OUT=$S/accept/out; mkdir -p $OUT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
H=$S/x175/external-review/library-audit-2026-12-06
cell() { # arm spec tag
  local arm=$1 spec=$2 tag=$3
  local pp=""; [ "$arm" = baseline ] && pp=$S/base/src
  (cd $H && PYTHONPATH=$pp timeout 7000 $PY -m harness cell $spec --out $OUT/$tag-$arm 2>&1 | tail -2)
  echo "done $tag $arm $(date +%T)"
}
cell candidate $S/spec-k1.json k1
cell candidate $S/spec-k5.json k5
for r in 1 2 3; do
  cell baseline $S/spec-sim.json sim-r$r; cell candidate $S/spec-sim.json sim-r$r
  cell baseline $S/spec-c10k.json c10k-r$r; cell candidate $S/spec-c10k.json c10k-r$r
done
$PY $S/accept/quantile_control.py > $OUT/quantile-control.jsonl 2>/dev/null; echo "done quantile $(date +%T)"
G=$S/x176/rows/X176/probes
for r in 1 2 3; do
  for arm in baseline candidate; do
    pp=""; [ "$arm" = baseline ] && pp=$S/base/src
    (cd $G && PYTHONPATH=$pp timeout 5400 $PY p02_scale.py 10000 100 continuous L0 marginal_g2 2>/dev/null | grep '^{' | sed "s/^{/{\"arm\": \"$arm\", \"rep\": $r, /") >> $OUT/marginal-g2.jsonl
    echo "done g2 10k $arm r$r $(date +%T)"
  done
done
for n in 30000 100000; do
  (cd $G && timeout 5400 $PY p02_scale.py $n 100 continuous L0 marginal_g2 2>/dev/null | grep '^{' | sed "s/^{/{\"arm\": \"candidate\", \"rep\": 1, /") >> $OUT/marginal-g2.jsonl
  echo "done g2 $n $(date +%T)"
done
echo ALL DONE
