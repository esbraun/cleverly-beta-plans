set -e
git -C plans rev-parse HEAD
git -C tmle rev-parse HEAD
git -C base rev-parse HEAD
git -C tmle log --oneline ab7b9df6ae9d323ca24831803b1a2ad1e06a211b..HEAD -- src tests/unit
cd tmle/src/cleverly
for pair in longitudinal/sequential:5510 msm:256 estimators/reduced:676 estimators/iptw:1614 estimators/iptw:1615 estimators/targeting:207 estimators/targeting:2906 riesz/direct:273 riesz/dictionary:213 riesz/dictionary:556 riesz/min_distance:128 riesz/min_distance:457 inference/influence:3381 estimators/dose_response:2321; do
 echo "$pair"; sed -n "${pair#*:}p" "${pair%:*}.py"
done
