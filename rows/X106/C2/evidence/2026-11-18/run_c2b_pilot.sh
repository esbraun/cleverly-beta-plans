PY=/tmp/venv/bin/python
for i in 1 2 3 4 5; do
  $PY drive.py candidate /tmp/wt/cand 8000 plain    1 3600 c2b-pilot-8k
  $PY drive.py candidate /tmp/wt/cand 8000 grid-off 1 3600 c2b-pilot-8k
done
