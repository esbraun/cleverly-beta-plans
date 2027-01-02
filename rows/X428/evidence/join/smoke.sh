set -e
for n in x428 mar_hidden x399; do
 owner=side
 if [ "$n" = x428 ]; then owner=base; fi
 for ext in py md; do
 cmp "$owner/tests/studies/$n.$ext" "tmle/tests/studies/$n.$ext"
 done
 echo "$n unchanged"
 time python -m tests.studies.$n smoke
done
