PY=/tmp/venv/bin/python
$PY drive.py candidate /tmp/wt/cand 32000 grid-off 1 43200 c2b-pilot-32k
for i in 4 5; do
  $PY drive.py candidate /tmp/wt/cand 32000 plain    1 43200 c2b-pilot-32k
  $PY drive.py candidate /tmp/wt/cand 32000 grid-off 1 43200 c2b-pilot-32k
done
