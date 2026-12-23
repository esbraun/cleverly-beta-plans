# X237 runner: source this once per machine. Needs PLANS (plans checkout) and BRANCH (your session's plans branch).
# It is safe to run again. It creates the checkpoint worktree and /tmp/x237-ckpt.sh.
W=/tmp/x237-ckpt
git -C "$PLANS" fetch -q origin main
FROM=origin/main
if git -C "$PLANS" ls-remote --exit-code origin "refs/heads/$BRANCH" > /dev/null; then
  git -C "$PLANS" fetch -q origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH"
  FROM="origin/$BRANCH"
fi
[ -e "$W/.git" ] || git -C "$PLANS" worktree add -q --no-track -B x237-ckpt "$W" "$FROM"
cat > /tmp/x237-ckpt.sh <<EOF
set -e
R=\$HOME/.cache/cleverly/runs; N=\$(date -u +%Y%m%dT%H%M%S); L=/tmp/x237-ckpt.last
mkdir -p $W/ckpt/x237
touch /tmp/x237-ckpt.now
cd \$R
if [ -e \$L ]; then NEWER="-newer \$L"; else NEWER=""; fi
find in-sample-design-width -type f ! -name '*.partial' ! -name '*.tmp' ! -name '*.started' \$NEWER -print0 > /tmp/x237-ckpt.list
[ -s /tmp/x237-ckpt.list ] || exit 0
tar --null -T /tmp/x237-ckpt.list -cf - | split -b 45M - $W/ckpt/x237/\$N.tar.
cp /tmp/x237-freeze.txt $W/ckpt/x237/freeze.txt
cd $W
git add -f --sparse ckpt/x237
git commit -qm "X237 run checkpoint \$N"
git push -q origin HEAD:refs/heads/$BRANCH
mv /tmp/x237-ckpt.now \$L
EOF
