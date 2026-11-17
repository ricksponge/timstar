#!/bin/bash
# usage: livrer.sh T01 4 "Titre du ticket"
set -e
T=$1; N=$2; TITRE=$3
cd /home/claude/game_gend
BR=$(git branch --show-current)
[ "$BR" = "main" ] && { echo "ERREUR: sur main"; exit 1; }
make >/tmp/make.log 2>&1 || { echo "ECHEC make"; tail -20 /tmp/make.log; exit 1; }
make test >/tmp/test.log 2>&1 || { echo "ECHEC make test"; tail -30 /tmp/test.log; exit 1; }
tail -4 /tmp/test.log
[ -f /home/claude/gb-tools/pr/$T.md ] || { echo "ERREUR: notes PR absentes"; exit 1; }
git add -A
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$T : $TITRE

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0122ZcPkAUYo99fRQs1trYsG" || echo "(rien a valider)"
git -c push.negotiate=true push -q -u origin "$BR" 2>&1 | grep -v "negotiation" | tail -2
BODY="Ferme #$N

$(cat /home/claude/gb-tools/pr/$T.md)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_0122ZcPkAUYo99fRQs1trYsG"
PR=$(gh api repos/ricksponge/game_gend/pulls -f title="$T · $TITRE" -f head="$BR" -f base=main -f body="$BODY" --jq '.number')
echo "PR #$PR"
sleep 2
gh api -X PUT repos/ricksponge/game_gend/pulls/$PR/merge -f merge_method=squash --jq '.merged'
gh api -X PATCH repos/ricksponge/game_gend/issues/$N -f state=closed --jq '.state'
git checkout -q main && git pull -q origin main && git branch -q -D "$BR" && git push -q origin --delete "$BR" 2>/dev/null || true
git log --oneline | head -1
