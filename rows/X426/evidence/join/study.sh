set -e
git -C tmle diff --exit-code 5c391905f006c9b32ab710b8ed0866f695aa2fd7 HEAD -- tests/studies/mar_hidden.py tests/studies/mar_hidden.md
sha256sum {driver,tmle}/tests/studies/mar_hidden.{py,md}
for d in driver tmle; do
 PYTHONPATH=$PWD/$d/src:$PWD/$d python plans/rows/X426/evidence/join/smoke.py >$d.jsonl 2>$d.time
done
python plans/rows/X426/evidence/join/compare.py
