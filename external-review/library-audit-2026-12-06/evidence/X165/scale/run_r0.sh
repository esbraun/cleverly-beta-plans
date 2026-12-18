cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
PY=/home/user/venv/bin/python
$PY -m harness ladder --route /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py:snmm --data '{"family":"longitudinal","censoring":false}' --groups R0,n,p --out /tmp/audit-X165/ladder-snmm
$PY -m harness ladder --route /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py:blip --data '{"family":"longitudinal","censoring":false}' --groups R0,n,p --out /tmp/audit-X165/ladder-blip
$PY -m harness ladder --route /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py:learned --data '{"family":"longitudinal","nodes":2}' --groups R0 --out /tmp/audit-X165/ladder-learned
$PY -m harness ladder --route /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py:separable --data '{"family":"discrete_survival","intervals":20}' --groups R0 --out /tmp/audit-X165/ladder-separable
echo ALLDONE
