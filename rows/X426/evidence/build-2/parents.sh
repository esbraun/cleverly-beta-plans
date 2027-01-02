set -e
for rev in 6773ab0c 77aa2aa2; do
 mkdir -p "$rev"
 cp -r base/src "$rev/"
 for path in $(git -C tmle diff --name-only "$rev" HEAD -- src); do
  git -C tmle show "$rev:$path" >"$rev/$path"
 done
done
