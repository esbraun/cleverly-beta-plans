cd $TMLE; export PYTHONPATH=$TMLE PYTHONDONTWRITEBYTECODE=1 FIRST_SEED=500000
P=python; A=$SCRATCH; R=$A/raw
$P $A/tilt_drift.py $R/tm_1000_2.csv 40 3 10 1000 2
$P $A/tilt_drift.py $R/tm_50000_14.csv 50 3 10 50000 14
$P $A/tilt_drift.py $R/tm_100000_20.csv 90 3 10 100000 20
PAIRS=1 $P $A/tilt_drift.py $R/tp_100000_20.csv 180 3 10 100000 20
PAIRS=1 $P $A/tilt_drift.py $R/tip_1000_2.csv 25 3 0 1000 2
PAIRS=1 $P $A/tilt_drift.py $R/tip_100000_20.csv 60 3 0 100000 20
PAIRS=1 $P $A/ovb2.py $R/rp_2000_2.csv 45 3 rule moderate 2000 2
PAIRS=1 $P $A/ovb2.py $R/rp_100000_14.csv 130 3 rule moderate 100000 14
$P $A/ovb2.py $R/rm_2000_2.csv 30 3 rule moderate 2000 2
$P $A/ovb2.py $R/rm_100000_14.csv 45 3 rule moderate 100000 14
PAIRS=1 $P $A/ovb2.py $R/gp_2000_2.csv 25 3 regime moderate 2000 2
PAIRS=1 $P $A/ovb2.py $R/gp_100000_14.csv 50 3 regime moderate 100000 14
$P $A/opt2.py $R/op_2000_2.csv 45 3 2000 2
$P $A/opt2.py $R/op_100000_14.csv 270 3 100000 14
echo ALLDONE
