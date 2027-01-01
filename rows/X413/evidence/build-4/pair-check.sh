set -e
cd "$W/joined"
export PYTHONPATH="$PWD/src:$PWD"
python "$B/../build/audit.py" "$W/fresh" > "$W/fresh-audit"
# Keep the old check as a control. REPAIR's measured trial reverses its note.
if python "$B/pairs.py" "$W/fresh" > "$W/before" 2>"$W/old-error"; then exit 1; fi
tail -1 "$W/old-error"
sed 's/^pair(24,"atmle","ordinary","note one-follower shift")$/assert not has(cases["atmle"],"note one-follower shift")\nprint("24 atmle shift measured, no unchecked note")/' "$B/pairs.py" > "$W/measured.py"
python "$W/measured.py" "$W/fresh" > "$W/fresh-pairs"
diff -U0 "$E/pairs.txt" "$W/fresh-pairs" | tail -n +3
cat "$W/fresh-audit"
