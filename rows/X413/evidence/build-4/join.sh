# Run on JOIN. B and E are the absolute build-3 and build-4 evidence directories.
# In W/refs export repair, build-review-2 and build-review-2b from the plans main evidence tree.
# Link W/refs/rev3 to the pinned rev3 evidence. W/part3 is the PART3 checkout.
set -e
D="$W/refs/repair"
sed 's/from cleverly.inference._readings import remeasure/def remeasure(previous, current, cluster): return current/' "$D/variance.py" > "$D/contrast.py"
for task in 'check.py route.py' design.py contrast.py score.py jack.py; do
 python "$D/"$task
done > "$E/join.txt"
cat "$B"/readings-*.jsonl > "$W/records"
python "$B/pairs.py" "$W/records" > "$E/pairs.txt"
python "$B/../build/audit.py" "$W/records" > "$E/audit.txt"
python "$B/intervals.py" "$W/interval" > "$E/intervals.txt"
cmp "$B/pairs.txt" "$E/pairs.txt"
cmp "$B/audit.txt" "$E/audit.txt"
cd "$W/part3"
PYTHONPATH="$PWD/src:$PWD" python "$B/intervals.py" "$W/baseline-int" > "$E/intervals-p3.txt"
cmp "$E/intervals.txt" "$E/intervals-p3.txt"
echo done
