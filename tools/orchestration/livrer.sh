#!/bin/bash
# usage: livrer2.sh DOSSIER T01 4 "Titre du ticket"
set -e
DIR=$1; T=$2; N=$3; TITRE=$4
cd "$DIR"
BR=$(git branch --show-current)
[ -z "$BR" ] && { echo "ERREUR: pas de branche"; exit 1; }
[ -f tools/orchestration/pr/$T.md ] || { echo "ERREUR: notes PR absentes"; exit 1; }
C() { git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q "$@"; }
MSG="$T : $TITRE

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0122ZcPkAUYo99fRQs1trYsG"
git add -A; C -m "$MSG" || true
git fetch -q origin
if ! git -c user.name="Claude" -c user.email="noreply@anthropic.com" merge -q --no-edit origin/main >/tmp/merge_$T.log 2>&1; then
  CONF=$(git diff --name-only --diff-filter=U)
  if [ "$CONF" = "gendarme.gbc" ]; then
    git checkout -q --theirs gendarme.gbc; make >/dev/null 2>&1 || true; git add gendarme.gbc; C --no-edit
  else
    echo "CONFLITS:"; echo "$CONF"; git merge --abort; exit 2
  fi
fi
make clean >/dev/null 2>&1; make >/tmp/make_$T.log 2>&1 || { echo "ECHEC make"; tail -20 /tmp/make_$T.log; exit 1; }
make test >/tmp/test_$T.log 2>&1 || { echo "ECHEC make test"; tail -30 /tmp/test_$T.log; exit 1; }
tail -2 /tmp/test_$T.log
git add -A; C -m "$T : cartouche refaite apres fusion de main" 2>/dev/null || true
git -c push.negotiate=true push -q -u origin "$BR" 2>&1 | grep -v "negotiation\|^remote" | tail -2
BODY="Ferme #$N

$(cat tools/orchestration/pr/$T.md)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_0122ZcPkAUYo99fRQs1trYsG"
PR=$(gh api repos/ricksponge/game_gend/pulls -f title="$T · $TITRE" -f head="$BR" -f base=main -f body="$BODY" --jq '.number')
echo "PR #$PR"; sleep 2
gh api -X PUT repos/ricksponge/game_gend/pulls/$PR/merge -f merge_method=squash --jq '.merged'
gh api -X PATCH repos/ricksponge/game_gend/issues/$N -f state=closed --jq '.state'
git fetch -q origin && git checkout -q --detach origin/main && git branch -q -D "$BR"
git log --oneline | head -1
