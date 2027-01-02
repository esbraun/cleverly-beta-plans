set -eu
E=plans/rows/X428/evidence/join
bash "$E/checks.sh" tools >tools-final.log 2>&1
bash "$E/final_checks.sh" >docs-final.log 2>&1
for f in x428_mutations mutations more_mutations; do
 python "$E/$f.py" >"$f-final.log"
 cmp "$f-final.log" "$E/$f.txt"
done
python "$E/matrix.py" >matrix-final.log
cmp matrix-final.log "$E/tmle.jsonl"
bash "$E/checks.sh" required >required-final.log 2>&1
