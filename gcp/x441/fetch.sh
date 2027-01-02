#!/bin/bash
# Verify and extract the eight exports from the bucket, into ~/x/INDEX
. ~/env.sh
mkdir -p ~/dl ~/x; 
for i in 1 2 3 4 5 6 7 8; do
 src="$BUCKET/study-x441-b-s$i-of-8"; mkdir -p ~/dl/$i
 gcloud storage cp "$src/*/*.tgz" "$src/*/*.sha256" ~/dl/$i/ 2>/dev/null
 (cd ~/dl/$i; test "$(ls *.tgz | wc -l)" = 1; sha256sum -c *.sha256; ls -l *.tgz | cut -d' ' -f5)
 mkdir ~/x/$i; tar -xzf ~/dl/$i/*.tgz -C ~/x/$i
 python - ~/x/$i <<'P'
import json,sys
r=sys.argv[1]; m=json.load(open(r+"/manifest.json")); a=json.load(open(r+"/attempts.json"))
rc=json.load(open(r+"/receipt.json"))
print("index",m["identity"]["index"],"sealed",m["sealed"],"files",len(rc["files"]),"retried",len(rc["retries"]),"attempts",[(x["operation"],x["start"]) for x in a])
P
done
python ~/names.py ~/x
echo FETCH_DONE
