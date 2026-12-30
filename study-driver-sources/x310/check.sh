export HOME=/srv/study; cd ~
echo "VM $(hostname -s) chunks $(ls x310-out/chunks 2>/dev/null | grep -c 'parquet$')"
tail -1 state.log
grep -h -E "UNEXPECTED|^refused|Traceback" x310.log 2>/dev/null | head -3
grep -h -E "STOP|SNAPFAIL" state.log
tail -1 x310.log 2>/dev/null
[ -f done.rc ] && echo "DONE rc=$(cat done.rc)"
exit 0
