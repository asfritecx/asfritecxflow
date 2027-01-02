# Worktrees and subagent dispatch: paths, live trees and shared files

## Every change is made in a worktree

The main checkout stays on its main branch and clean, so the user can build, run or review from it at any time, and an unfinished run never sits in it. So every change to a file is made in a worktree, a one-line fix included, with or without `/asfritecxflow`.

- Exceptions, none of them the project's code: a file that git ignores (a handoff note, for example), and notes under `docs/agent-knowledge/` from a run that changes no other file, `release-guardian`'s profile and check scripts there included. Taking handled entries out of the proposals inbox there is tidying, not a change. The first install of this workflow is made there too, until it is committed. A folder that isn't a git repository, or has no commit yet, has no worktree to use.
- Work the user keeps in the main checkout is moved into a worktree, with their word, before it is changed.
- The optional hook `.claude/hooks/worktree-only.sh`, where it is installed, refuses an Edit or a Write to a file of the main checkout that git tracks or would track, except under `docs/agent-knowledge/`, and one to the repository's `.git/config` or `.git/hooks/`. It can't tell whether a run changes other files, it doesn't see a file that a shell command changes or one inside a submodule, and a fault in its Python part lets the edit through. There, and in a project without the hook, the rule has to be kept without it.
- How to open, use and close a worktree, and how to move work into one: `.claude/skills/asfritecxflow/references/worktree-runs.md`.

## What a subagent sees

A subagent's working directory doesn't reliably follow the session. In a worktree session a dispatch has resolved relative paths against the main checkout, and in a plain checkout a writer has created a stray `.claude/` tree beside its target files. The writer's own report showed nothing wrong in either case, so the checks below are the main thread's.

## Paths

- In a worktree session, give every dispatch absolute paths under the worktree root and say "do not resolve paths relative to your working directory".
- An edit that fails with "file does not exist" for a file that exists only in the worktree means the agent is writing to the wrong tree.
- Writers never create per-agent memory folders under `.claude/`, and every write brief says "write no per-agent memory files". Knowledge changes go to `docs/agent-knowledge/`, and only through a file the brief assigns.
- When you verify a writer's work, treat an untracked `.claude/` directory anywhere below the repo root as a wrong-directory write. Move any content that is needed to the place that owns it and delete the stray tree; don't commit it.

## Live changes in the tree

- Before every write dispatch, record `git status --porcelain` in the worktree, plus `git diff` for any already-dirty file the dispatch could touch. For the main checkout, where git can't be aimed from inside a worktree entered with `EnterWorktree`, record the `shasum` of the files the dispatch could touch there, and which of them don't exist. Afterwards also look there for files newer than the dispatch (`find <main checkout> -newer <a file written just before it>`, without `.git`, `.claude/worktrees` and the folders for packages and build output). After the dispatch, compare both trees with those records before you report the work done. A check made only afterwards can't show damage to a file that was already dirty.
- Every write brief says that other agents and the user may have live changes in the tree, that the writer preserves unrelated edits, and that it never uses `git restore`, `git reset`, `git checkout --` or `git stash` in any form. A scoped `git stash push -- <file>` still reverts that file's whole uncommitted diff, not only the agent's own edit. For a red check, tell the writer to disable and restore the call site with Edit.
- To recover from a wrong-tree write: export the misapplied diff as a patch, `git apply` it in the correct tree, then reverse exactly those hunks in the wrong tree with `git apply -R <patch>`. Never `git checkout --` the affected files, because that restores each whole file from the index and destroys any uncommitted edits already in it. Never revert the whole tree, because it may hold another session's work.

## What the git guard blocks, when installed

The optional `.claude/hooks/git-guard.sh` (PreToolUse on Bash; parser in `.claude/hooks/git-guard.py`) blocks these for the main thread and subagents alike:

- `git stash`, except the read-only `list` and `show`;
- `git restore`, `git reset` and `git clean -f`;
- `git checkout -- <path>`, `.`, `-f`, `-p`, `<tree-ish> <path>`, and `<path>` for an existing or deleted tracked file;
- `git switch --discard-changes` or `-f`;
- a pull, rebase or merge that would autostash, through `--autostash` or a true `rebase.autoStash` / `merge.autoStash` setting (`--no-autostash` allows it; `--continue`, `--abort` and the other in-progress actions always pass);
- `git worktree remove --force`.

The hook also reads a heredoc or here-string that a shell runs as its script, `$(…)`, and `python`/`node`/`perl`/`ruby` one-liners that exec a literal command. It doesn't follow computed arguments or script files, and it allows the command when `python3` is missing or the parser errors, so every write brief still carries the rule. The user can run any of these commands with `! git …`. The Codex twin is instruction-only, and so is this rule in a project without the hook. Regression cases: `.claude/hooks/cases.txt`.

## Several writers on one tree

- Parallel writers need disjoint file sets. That keeps the tree safe, but not claims that span files: a brief that says "record X as already true" while another dispatch is still producing X tells the writer to verify X before writing and again just before it reports.
- A parallel assistant on the same tree (a Codex session beside a Claude session, or the reverse) is a writer you don't control. Its handoff brief gives it: its own named file set, disjoint from every live dispatch; its own isolated copy for anything it builds or serves, never the owning session's ports or test database; an append-only rule for any shared ledger, register or `decisions.tsv`; and a hand-back report that lists every file it touched. Review that delta like any writer's (inspect, re-run the checks, review gate) before you build on it.
- A brief never tells an agent to delete a directory it didn't create. When a writer may need a scratch file, name a new subdirectory for that agent alone and say "delete only the files you created there". Keep anything a later step needs, such as evidence logs and env files, outside every path a brief hands to an agent.
