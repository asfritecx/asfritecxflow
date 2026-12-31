#!/usr/bin/env bash
# PreToolUse (Edit|Write|NotebookEdit): refuses a change to a file of the main checkout.
# Only exit 10 from worktree-only.py blocks; a missing python3 or any other fault lets the edit run.

command -v python3 >/dev/null 2>&1 || exit 0

python3 -I -W ignore "$(dirname "$0")/worktree-only.py"
rc=$?
[ "$rc" -eq 10 ] && exit 2
exit 0
