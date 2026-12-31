#!/usr/bin/env bash
# SessionStart hook: one line for each checkout or worktree whose docs/agent-knowledge/PROPOSALS.md holds
# unhandled proposals. The capture hook files a note where the session is, not where it started.
# Silent when every inbox is empty or missing; always exits 0.

here="$(cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null && pwd -P)" || exit 0
# The project may sit in a subfolder of its repository, so look at the same subfolder of every worktree.
inbox="$(git -C "$here" rev-parse --show-prefix 2>/dev/null)docs/agent-knowledge/PROPOSALS.md"
mine="$here/docs/agent-knowledge/PROPOSALS.md"
trees="$(git -C "$here" worktree list --porcelain 2>/dev/null | sed -n 's/^worktree //p')"

report() {
  local n what
  n="$(grep -c '^## [0-9]\{4\}-[0-9]\{2\}-[0-9]\{2\}T' "$1" 2>/dev/null || true)"
  [ "${n:-0}" -gt 0 ] 2>/dev/null || return 0
  what="validate each, then apply, reject or defer it"
  # Another worktree's notes may belong to a run that is still working there.
  [ "$1" = "$mine" ] || what="$what, only if that is your run's worktree or no run works there"
  echo "knowledge proposals pending: ${n} in ${1#"$here"/} -- ${what} (.claude/skills/asfritecxflow/references/knowledge-proposals.md)"
}

if [ -z "$trees" ]; then
  report "$mine"
else
  while IFS= read -r tree; do report "$tree/$inbox"; done <<EOF
$trees
EOF
fi
exit 0
