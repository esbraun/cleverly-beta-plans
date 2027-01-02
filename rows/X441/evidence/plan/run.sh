# Run three workers, one numerical thread each. First run pilot as in pilot.txt.
for s in 0 1 2; do
  jobspec=()
  for ((i=s;i<30;i+=3)); do jobspec+=(small12:$((100+i*100)):100); done
  for law in moderate small8 reverse response more lower rare ordinary extrap poor fold; do
    jobspec+=($law:$((100+s*100)):100)
  done
  "$py" -u "$E/screen.py" "${jobspec[@]}" >"worker$s.log" 2>&1 &
done
