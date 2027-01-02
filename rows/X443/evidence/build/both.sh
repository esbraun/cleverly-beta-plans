set -eu
for tree in base tmle; do
    (cd "../$tree"
     export PYTHONPATH="$PWD/src:$PWD"
     python -c 'import cleverly, pathlib; assert pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path.cwd() / "src")'
     python "$1/$2.py" >"$1/$2-$tree.txt")
done
diff -u "$1/$2-base.txt" "$1/$2-tmle.txt"
