# Read commit metadata only. No network access or lazy checkout.
export GIT_NO_LAZY_FETCH=1
for row in x385-ratios-pairs x413-part3 x414; do
    git log -1 --format='%h %s' origin/codex/$row
    git diff --name-only HEAD...origin/codex/$row -- src/cleverly/{estimators/tmle,inference/{results,influence,_hidden},sensitivity/_tilt_targeting}.py
done
echo 'X414 changes to the five modules after the X413 join'
git diff --name-only 08388378b..origin/codex/x414 -- src/cleverly/{estimators/tmle,inference/{results,influence,_hidden},sensitivity/_tilt_targeting}.py
