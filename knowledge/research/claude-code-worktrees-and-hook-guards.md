# Claude Code worktrees and hook guards

Fetched 2026-12-29 from the live raw docs (`code.claude.com/docs/en/<page>.md`: worktrees, hooks, hooks-guide, settings, settings-reference, permissions, tools-reference, best-practices, features-overview, changelog), with Claude Code CLI 2.1.358 installed. TTL 30 days. Lines marked "ran" and the section "Observed on 2026-12-30" come from throwaway sessions on one macOS installation, not from the docs.

General hook events and subagent frontmatter live in [claude-code-subagents.md](claude-code-subagents.md).

## Guards fail open unless told otherwise
- PreToolUse exit 2 blocks and sends stderr to Claude. Exit 0 with no output is no decision. A missing script, a crash, any other exit code, invalid JSON or a timeout lets the call run (hooks.md, "Exit code output", "Timeouts").
- `"onFailure": "block"` on the handler turns those failures into a block (v2.1.295+ for command and HTTP hooks). It has no effect on Stop, SubagentStop, TaskCompleted, TeammateIdle or async hooks.
- An odd exit code with valid JSON lets the JSON decide; under `onFailure: "block"` it counts as a failure.
- Exit 2 and JSON deny are both supported and the docs rank neither: use one per hook. JSON must be the only stdout, with `permissionDecision` inside `hookSpecificOutput`.
- In auto mode a PreToolUse `ask` normally goes to the permission prompt and the classifier doesn't decide it; in a `-p` run it counts as a refusal.
- A hook that has to ask on its own faults needs inner time limits shorter than its `timeout`: a cancelled process prints nothing (hooks.md, "Timeouts", 2027-01-01).
- Default timeout 600 s for command hooks. Exec form (`args`, even empty) is preferred for path placeholders.
- Matching hooks run in parallel; deny > defer > ask > allow. One hook's deny doesn't stop another's side effects. Only one hook should return `updatedInput`.
- `if` holds one permission rule, is best effort, and works on tool events only; on other events the hook never runs. A `Bash` matcher also covers Monitor commands (v2.1.314+).
- Edits to the hooks block reload in the running session. When a script edit applies is undocumented (inferred: next call). Auto mode checks edits to hook scripts (v2.1.346).
- `$CLAUDE_CODE_REMOTE` is `"true"` in remote web environments and not set in the local CLI.
- A broken bash hook doesn't fail open by itself. `bash <script>` exits 2 on a syntax error and on left-over conflict markers, and so do `python3 <missing file>` and a bad `grep` pattern under `set -e`; 2 is the code that blocks. Only a missing script gives 127. A hook that must fail open signals a block with a private exit code that a small wrapper turns into 2, as `.claude/hooks/git-guard.sh` does with 10 (ran 2026-12-30, macOS bash).

## SubagentStop
- Exit 2 with blank stdout and stderr containing "No such file" or "can't open" is treated as non-blocking; print `decision: "block"` JSON and exit 0 instead.
- Conflict in the docs: hooks.md says `last_assistant_message` is only the closing text for agents that report through SubagentHandback; the changelog says it now holds the report. Observed on 2.1.358: it held the report (below).

## Hook paths in a worktree
- `CLAUDE_PROJECT_DIR` is the directory the session started in: the worktree with `--worktree` or when started inside it, still the original checkout after a mid-session EnterWorktree. Input `cwd` follows Claude.
- So a script that exists only in the worktree isn't found by a session that started in the main checkout (inferred).
- Which settings file's hooks apply after EnterWorktree into `.claude/worktrees/` is not documented. For paths outside it, project configuration moves with the session. `/cd` applies the new directory's settings and hooks (v2.1.246+).
- `settings.local.json` is read from the main checkout's root.

## Creating and entering worktrees
- Default place `.claude/worktrees/<name>/`, branch `worktree-<name>`, base `origin/<default-branch>`. `worktree.baseRef: "head"` uses local HEAD; it can't name a branch. For an existing branch use `git worktree add <path> <branch>`.
- Reopening a name can reset a clean, commit-free worktree to the default branch. Reusing the name after `git worktree remove` overwrites its branch without a check.
- EnterWorktree by `path`: must be a registered worktree; outside `.claude/worktrees/` it always asks. From inside a worktree only `path` targets under `.claude/worktrees/` work.
- `.worktreeinclude` copies files that match and are gitignored, for worktrees Claude Code creates with git. Dependencies are not installed; `worktree.symlinkDirectories` can link `node_modules`.
- WorktreeCreate replaces the git logic and must print the path; it doesn't run for `git worktree add` through Bash. WorktreeRemove runs only for hook-made worktrees.
- Gitignore `.claude/worktrees/`.

## Isolation
- Sessions started with `--worktree` or moved by EnterWorktree, and their subagents, are refused: Edit/Write/NotebookEdit to the main checkout, commands running there, and git redirects visible in the command text.
- Not caught: `cp`, shell redirects, git inside scripts, paths computed at run time. Refused as a whole, though it only reads: a subagent's Bash command that held `git -C <main checkout> status` (seen 2026-12-30). A plain `cd worktree && claude` start is not listed as isolated (inferred: no checks).

## Leaving
- Interactive exit removes a clean unnamed worktree and its branch; otherwise it asks. Gitignored files don't count as work and can be lost. `-p` runs never clean up.
- ExitWorktree keeps or removes. It refuses removal while tasks may run there (v2.1.326+). The live tool text (2026-12-29) says it won't remove a worktree entered by `path`.

## Blocking edits in one directory
- `Edit(/dir/**)` deny covers all built-in edit tools and recognised Bash file commands, in every mode; scripts and MCP servers escape it. `Write(path)` rules never match. `//` is absolute; `/` anchors at the primary working directory in project settings.
- A PreToolUse hook on `Edit|Write` gets an absolute `tool_input.file_path`; shell writes escape it, and the matcher as written leaves out NotebookEdit. Combine both, and use the sandbox for OS-level limits.
- `permissions.blockWritesOutsideWorkingDirectories` (v2.1.314+) removes the worktree tools.

## Choosing the mechanism
- features-overview.md: "If a rule must hold every time, make it a hook rather than a prompt instruction."
- best-practices.md: "keep the enforced set small", and "if you have hooks for things that are only preferences, delete them and let Claude decide."
- A check on what git does can live in git's own hooks instead of in a `PreToolUse` hook that reads the command's text. The env-vars page (read 2026-12-30): `CLAUDE_CODE_CHILD_SESSION` is `1` in what the Bash, PowerShell and Monitor tools, hook commands and the status line start (v2.1.172+), and it is the one to use for "spawned directly by a tool call or hook"; `CLAUDECODE` is `1` there too, and also in MCP servers and in an IDE extension's integrated terminal, where the user types. So a git hook that tests the first can act on Claude's commits only. Observed 2026-12-30 (git 2.55): both are in the Bash tool's shell, in the main session and in a subagent. Linked worktrees share one hooks folder. Inside the hook, `git rev-parse --show-toplevel` names the tree being committed, through `git -C`, after a `cd`, over a continued line and from a script file. Git asks `pre-commit` at a commit and an amend, `pre-merge-commit` at a merge commit and `pre-push` at a push, and none of the three at a `cherry-pick`, a `revert`, a plain `rebase` or a `git am`; `--no-verify` skips them. A program that one of Claude's commands opens (an editor, a `tmux` server) inherits the variable and passes it to the terminals the user opens in it (inferred; macOS `open` says so in its manual page). Not checked: whether a command the user types after `!` has the variable.
- A `pre-merge-commit` hook that refuses doesn't undo the merge: the other branch's files stay in the folder, staged, with `MERGE_HEAD` set, until `git merge --abort`. Have what the hook wants in place before merging in a folder that something else builds from, or install no hook for merges. (ran 2026-12-30, git 2.55)
- A Claude Code hook in the tracked `.claude/settings.json` comes with every clone. One of git's own hooks lives in `.git` and has to be installed in each, so moving a guard from the first to the second drops it from cloud sessions unless something installs it there, a `SessionStart` hook for one.
- Git skips a hook file that isn't executable and prints only a hint, so a check that an installed hook is in place has to test the executable bit as well as the content. A merge that stopped on conflicts does ask `pre-commit` when it is finished with `git merge --continue`; a merge without conflicts doesn't. (ran 2026-12-30, git 2.55)
- `git rev-parse --git-path hooks` follows `core.hooksPath`. When that comes from the global git config, or the hooks folder is a link, the folder is shared by every repository on the machine, and a hook put there runs for all of them. An installer that runs unattended should write only into `<common folder>/hooks`. (ran 2026-12-30, git 2.55)
- Git 2.55 also runs hooks named in its config (`hook.<name>.event`, `hook.<name>.command`), beside a file in the hooks folder instead of in its place; an older git ignores them without a word. (ran 2026-12-30 by a reviewer)
- A hook that installs itself should copy from the repository's main checkout, not from the checkout a session happens to start in: otherwise the first branch a session starts on decides what gets installed, and the copy outlives the branch.
- A `claude -p` started from Claude's own Bash tool inherits both variables. Start it with `env -u CLAUDECODE -u CLAUDE_CODE_CHILD_SESSION` when the test is whether that session sets them itself. (inferred from how environments are inherited)

## Observed on 2026-12-30 (CLI 2.1.358, two `claude -p` sessions in a scratch clone)
- A session started in a clone's main checkout called `EnterWorktree`. Afterwards `CLAUDE_PROJECT_DIR` was still the start folder, and the hook input's `cwd` and the hook process's own working directory were the worktree: for the session's Bash call, a subagent's Bash call, `SubagentStart`, `SubagentStop` and `PostToolUse` of `SubagentHandback`. The subagent events carried `agent_id` and `agent_type`.
- For that subagent, which reported through SubagentHandback, `SubagentStop`'s `last_assistant_message` was exactly as long as its report.
- A `claude -p` session started in a fresh clone ran the clone's project hooks with no trust prompt: the clone's own PreToolUse hook blocked a command. The project's `permissions.allow` entries were ignored there ("this workspace has not been trusted").
- Hooks given with `--settings <file>` ran beside the project's.
- A clone holds committed files only. To prove a hook that isn't committed yet, copy the changed hook files and `.claude/settings.json` into the clone first, and try something only the new hook refuses.

Primary sources:
- https://code.claude.com/docs/en/worktrees.md
- https://code.claude.com/docs/en/hooks.md
- https://code.claude.com/docs/en/hooks-guide.md
- https://code.claude.com/docs/en/settings.md
- https://code.claude.com/docs/en/settings-reference.md
- https://code.claude.com/docs/en/permissions.md
- https://code.claude.com/docs/en/tools-reference.md
- https://code.claude.com/docs/en/best-practices.md
- https://code.claude.com/docs/en/features-overview.md
- https://code.claude.com/docs/en/changelog.md
- https://code.claude.com/docs/en/env-vars.md (read 2026-12-30)

Unverified: which settings file's hooks block is in force after EnterWorktree; path-scoped rules after EnterWorktree; what a session started with `--worktree` loads; what a CLI older than 2.1.295 does with an `onFailure` field; whether a `!` command has `CLAUDE_CODE_CHILD_SESSION`; whether a cloud session's Bash tool has it.

Verification targets: `claude --version`; `/hooks` after EnterWorktree; a logged payload from a session started with `--worktree`; a missing script with and without `onFailure`.
