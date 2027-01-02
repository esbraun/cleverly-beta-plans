E=plans/rows/X426/evidence/join
mkdir -p tmp
for f in point contrasts overlap transform; do
 (case $f in point|contrasts) cd tmle; python ../$E/$f.py;; *) python $E/$f.py tmle;; esac) >$E/$f.txt
 echo $f $?
done
