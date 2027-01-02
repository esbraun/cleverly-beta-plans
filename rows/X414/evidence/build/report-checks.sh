# Run in the workspace shell with R, E and B set.
before python ../$R/probes/evidence.py ../tmle >recheck.jsonl 2>candidate.log
cmp recheck.jsonl "$E/texts.jsonl"
before python ../$E/panel.py >"$E/panel.txt"
(cd tmle && python ../$E/docs.py "$B" >../prose.log && python ../$E/offline.py >../sphinx.log 2>&1)
