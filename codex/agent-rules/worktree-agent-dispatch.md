# Worktrees and shared-checkout dispatch paths

## Every change is made in a worktree

The main checkout stays on its main branch and clean, so the user can build, run or review from it at any time, and an unfinished run never sits in it. So every change to a file is made in a worktree, a one-line fix included.

- Exceptions, none of them the project's code: a file that git ignores, and notes under `docs/agent-knowledge/` from a run that changes no other file, `release-guardian`'s profile and check scripts there included. Taking handled entries out of the main checkout's proposals inbox is tidying, not a change. The first install of this workflow is made there too, until it is committed. A folder that isn't a git repository, or has no commit yet, has no worktree to use.
- Work the user keeps in the main checkout is moved into a worktree, with their word, before it is changed: a patch, applied and compared in the worktree, then `git apply -R` in the main checkout. A new file isn't in the patch: it is copied, compared, then deleted. If anything differs, stop and leave the original alone.
- Open it before the first write, a saved kickoff record included, and after the user's OK on a job that waits for it. `git fetch`, then `git worktree add --no-track -b <type>/<slug> .claude/worktrees/<slug> <main>`, where `<main>` is the copy of the main branch that holds everything: the local one, or the remote's when it is ahead. When each has commits that the other lacks, ask. Without a remote, skip the fetch and use the local one. Both runtimes use that folder, which must be in the project's `.gitignore`.
- Work that continues a branch uses the worktree that holds it. Never switch the main checkout's branch.
- Install its packages before the first check. A worktree is a fresh checkout, without installed packages or git-ignored files such as `.env`. Don't link the main checkout's package folder into it: some build tools refuse a link that points outside the project. Ask the user before you copy a file that holds secrets.
- Add a proposal to the `PROPOSALS.md` of the run's worktree, or of the main checkout when the run opened none.
- Notes from a run that changed no other file may wait uncommitted in the main checkout. Say so in the report. The next run moves them into its worktree (a patch of `docs/agent-knowledge`, new files copied), compares them there, and only then takes them out of the main checkout. Leave them alone while another run works in the main checkout.
- The finish names the worktree, the branch and what isn't committed. Bring the main branch into the run's branch inside the worktree before a merge. Remove a worktree only after its merge, without `--force`.
- In the Claude runtime an optional hook (`.claude/hooks/worktree-only.sh`), when installed, refuses an edit in the main checkout. Codex has no such hook, so this rule is its only guard.

## Dispatch paths and live trees

- A subagent shares the repository filesystem but may begin with a working directory different from the one intended by the parent. In worktree sessions, put the absolute worktree root and owned paths in every write brief, and state "do not resolve paths relative to your working directory".
- Tell writers that other agents and the user may have live changes. They must preserve unrelated edits and must not use broad restore, reset, checkout, or stash operations (`git restore`, `git reset`, `git checkout --`, `git stash` in any form). A scoped `git stash push -- <file>` still reverts that file's whole uncommitted diff; prescribe edit-based disable/restore for red checks instead.
- Before dispatching a writer, record status for the intended checkout and any adjacent checkout that could be confused with it (plus a diff of any already-dirty file the writer could touch). Afterward, compare both states and inspect every owned file directly.
- In the Claude runtime, an optional PreToolUse hook (`.claude/hooks/git-guard.sh`), when installed, enforces the ban on stash (except the read-only `list`/`show`), restore, reset, destructive checkout, `clean -f`, force switches, autostash (`--autostash` or a true `rebase`/`merge.autoStash` config) and `worktree remove --force`, including when run through python/node/perl/ruby exec calls. Codex has no such hook, so this rule is its only guard. Treat any of these commands in a brief as a defect.
- A missing worktree-only file is a strong wrong-directory signal. Pause that edit, resolve the correct root, and verify neither checkout was changed unexpectedly.
- The wrong-directory hazard also occurs in single-checkout sessions: a writer whose targets sit under a nested folder can create a stray nested `.claude/` or other runtime directory there. Treat any such untracked directory below the repo root as a wrong-directory write; move needed content to its owned location and delete the stray tree. Writers never create per-agent memory directories.
- If a write lands in the wrong checkout, preserve both trees and move only the exact hunks after inspecting them (export a patch, apply it in the correct tree, reverse exactly those hunks in the wrong one). Avoid whole-file restoration that could discard unrelated work.

## Several writers on one tree

- When writers run concurrently on disjoint files but share factual dependencies, recheck those facts immediately before reporting. Disjoint write ownership does not make cross-file claims stable.
- A parallel assistant on the same tree (a Claude session beside this Codex session, or the reverse) is a writer you don't control. When you receive or give such a handoff: use a named file set disjoint from every live dispatch; use your own isolated copy for anything built or served, never the owning session's ports or test database; only append to a shared ledger, register or `decisions.tsv`; hand back a report listing every file touched. The owning session reviews that delta like any writer's before building on it.
- A brief never tells an agent to delete a directory it did not create. When a writer may need a scratch file, name a new subdirectory for that agent alone and say "delete only the files you created there". Keep anything a later step needs outside any path a brief hands to an agent.

The first section applies to every change to a file. The other two apply whenever a task uses a worktree or more than one checkout, or a brief uses absolute paths to tell shared working directories apart.
