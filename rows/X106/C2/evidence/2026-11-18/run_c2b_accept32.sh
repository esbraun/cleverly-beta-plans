PY=/tmp/venv/bin/python
for i in $(seq 1 8); do
  $PY drive.py candidate /tmp/wt/cand 32000 plain    1 43200 c2b-32k
  $PY drive.py candidate /tmp/wt/cand 32000 grid-off 1 43200 c2b-32k
done
