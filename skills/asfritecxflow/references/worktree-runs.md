# Worktree runs

Every change is made in a worktree. Why, and the exceptions: `.claude/rules/worktree-agent-dispatch.md`. This file says how.

1. **Open it before the first write**, a saved kickoff record included. On a job that waits for the user's OK, open it after that OK.
   - `<main>` is the project's main branch, whatever its name. `git fetch`, then start from the copy of it that holds everything: the local one, or the remote's when it is ahead (`git merge-base --is-ancestor <main> origin/<main>`). When each has commits that the other lacks, ask. Without a remote, use the local one.
   - `git worktree add --no-track -b <type>/<slug> .claude/worktrees/<slug> <that copy>`, then `EnterWorktree` with that path. `.claude/worktrees/` must be in the project's `.gitignore`.
   - Work that continues an existing branch uses `git worktree add .claude/worktrees/<slug> <branch>`, or enters the worktree that already holds it. Never switch the main checkout's branch.
   - Don't let `EnterWorktree` create it: by default it starts from the remote's default branch, without what isn't pushed, and it picks a branch name of its own.
   - From then on Claude Code refuses the session and its agents an Edit or a Write in the main checkout, a command that runs there, and a git command whose text aims at it. It doesn't see a `cp`, a shell redirect, git inside a script or a path worked out at run time, so the rule still has to be kept for those. Reading the main checkout works.
   - Without the `EnterWorktree` tool, work in the worktree by absolute path, or ask the user to start the session with `claude --worktree <slug>`, which opens the worktree you just made.
2. **Install its packages** before the first check. A worktree is a fresh checkout: it has no installed packages and no git-ignored files such as `.env`. Don't link the main checkout's package folder into it: some build tools refuse a link that points outside the project. Ask the user before you copy a file that holds secrets.
3. **Commit from inside**, and only as far as the user asked (`references/playbooks/multi-phase.md` § Per-phase cycle). When the project has a check before each commit, run it there, and never pass `--no-verify`.
4. **A changed hook, setting or agent isn't in force yet.** Hook scripts run from the checkout the session started in, and agents load when a session starts.
   - Prove a changed hook before the merge in a throwaway clone of the branch. A clone holds commits only, so copy the uncommitted files in. Then have a short session, started there with `env -u CLAUDECODE -u CLAUDE_CODE_CHILD_SESSION claude -p`, try something that only the new hook refuses. (Unsetting the two variables keeps it from counting as a child of this session.)
   - Restart and look again in the first session after the merge, and write a test that is still pending into the finish.
   - A hook that is broken in the main checkout is repaired the same way, in a worktree and by a merge. A session started with `claude --worktree <name>` runs that worktree's copies, so it has the repaired hook at once.
5. **Notes from a run that changed no other file** (the glossary, `PROPOSALS.md`) may wait uncommitted in the main checkout. Say so in the report. The next run takes them along before it enters its worktree:
   - `git diff -- docs/agent-knowledge > <scratchpad>/notes.patch`
   - `git -C <worktree> apply <scratchpad>/notes.patch`, and check that they arrived
   - `git apply -R <scratchpad>/notes.patch`
   - A new note file isn't in that patch. List them with `git ls-files --others --exclude-standard -- docs/agent-knowledge`, copy each to the same path in the worktree, then delete it in the main checkout.
6. **Work the user keeps in the main checkout** is moved into the worktree, with their word and before the session enters it, the way a wrong-tree write is (`.claude/rules/worktree-agent-dispatch.md`, "Live changes in the tree"): a patch, applied in the worktree and compared there, and only then `git apply -R` in the main checkout. A new file is copied, compared, then deleted. If anything differs, stop and leave the original alone.
7. **The finish** names the worktree and the branch, and what isn't committed.
   - Bring the main branch into the run's branch inside the worktree before a merge, so that the merge can't conflict in the main checkout.
   - Look at the main checkout's `docs/agent-knowledge/PROPOSALS.md`: a note from an agent that reported while the session was outside every worktree lands there. Read it from inside, and dispose of each entry in the worktree before the last commit. Take the entries out of the main checkout's file once the session has left the worktree, which puts that file back as the main branch has it.
   - Remove the worktree only after the merge: `git worktree remove <path>`, without `--force`.
