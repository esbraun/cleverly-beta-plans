PY=/tmp/venv/bin/python
for i in 1 2 3 4 5; do
  $PY drive.py candidate /tmp/wt/cand 32000 plain    1 43200 c2b-pilot-32k
  $PY drive.py candidate /tmp/wt/cand 32000 grid-off 1 43200 c2b-pilot-32k
done
