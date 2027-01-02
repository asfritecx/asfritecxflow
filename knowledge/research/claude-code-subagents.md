# Claude Code subagents, skills, hooks and workflows

Fetched 2026-12-13 from the live raw docs (`code.claude.com/docs/en/<page>.md`: sub-agents, skills, hooks, hooks-guide; second pass the same day, marked "p2": permissions, settings, tools-reference, env-vars, interactive-mode), with Claude Code CLI 2.1.346 installed. Sections marked "carried over 2026-11-21" come from the earlier fetch (CLI 2.1.330: model-config, workflows, output-styles, scheduled-tasks, changelog) and were not re-checked. TTL 30 days.

Fetch the raw `.md` pages, not search-engine copies, and re-check `claude --version` before relying on a version-gated claim. Worktrees, and what a hook guard can and can't stop, live in [claude-code-worktrees-and-hook-guards.md](claude-code-worktrees-and-hook-guards.md). Lines marked "local observation" were seen in one installation; they are not docs facts.

## Models and aliases (carried over 2026-11-21)
- Frontmatter `model`: `sonnet`, `opus`, `haiku`, `fable`, a full ID such as `claude-opus-5-5`, or `inherit` (re-confirmed 2026-12-13).
- Anthropic API (`opus` and `sonnet` re-read 2026-12-22): `opus` = Opus 5.6 and `sonnet` = Sonnet 5.6 (both v2.1.354+; Opus 5.5 and Sonnet 5.5 before that), `haiku` = Haiku 5.5 (v2.1.293+). `fable` = Fable 5.2 (v2.1.321+; Fable 5 in Claude apps gateway sessions). `best` = the same model as `opus` (v2.1.321+; earlier it followed `fable`). Foundry `opus` = Opus 5.6 (re-read 2026-12-22). Full IDs pin a version.
- Resolution order: per-call `model` → frontmatter `model` → `CLAUDE_CODE_SUBAGENT_MODEL` → the parent's model. Nested subagents inherit the spawning subagent's model. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+) forces the env model. `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` (v2.1.296) covers workflow agents only.
- Family-alias rule: an alias, per call or in frontmatter, runs the parent's exact model when the parent is in that family. Pin a full ID to hold a tier.
  - So a per-call `fable` from a Fable session runs the session's own model. It is a cross-family run only from an Opus, Sonnet or Haiku session.
- The Agent tool's per-call `model` takes an alias only, not a full ID or `inherit`. An alias passed per call sticks on resume. Since v2.1.327, a subagent with no model stays on its start model when resumed.
- Subagents inherit the session's thinking setting. `/tasks` shows each subagent's model and effort (v2.1.242+).
- Permission rules can gate per-call parameters: `Agent(model:fable)`, `Agent(isolation:worktree)`, `Bash(run_in_background:true)` (deny/ask only; value matched literally; re-read 2026-12-13 p2).
- Local observation 2026-11-21 (v2.1.330, live Agent tool schema): `model` is the enum `sonnet|opus|haiku|fable`; `effort` is `low|medium|high|xhigh|max`; `isolation` is `worktree|remote`; `subagent_type: "fork"` forks the conversation and ignores `model`; there is no `run_in_background` parameter.

## Effort (carried over 2026-11-21)
- Levels `low|medium|high|xhigh|max`. All five on Fable models, Opus 5.5/5, Sonnet 5.5/5, Haiku 5.5, Opus 4.8/4.7. Opus 4.6 and Sonnet 4.6 lack `xhigh`. An unsupported level falls back downward.
- Defaults: `medium` for Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5; `xhigh` for Opus 4.7; `high` otherwise.
- Per-call `effort` on the Agent tool (v2.1.292+) overrides frontmatter and sticks on resume. `CLAUDE_CODE_EFFORT_LEVEL` beats both.
- With no field or parameter: env → spawning subagent's or turn's level → `CLAUDE_CODE_SUBAGENT_EFFORT` → the session level, which applies on the same model only. Since v2.1.317, a subagent on another model uses that model's saved level or its default.
- Frontmatter `effort` overrides the session level but not `CLAUDE_CODE_EFFORT_LEVEL` (re-confirmed 2026-12-13).

## Fable cost and fallbacks (carried over 2026-11-21)
- Fable can bill to usage credits depending on plan and seat. Interactive sessions can show a consent prompt. Background and teammate sessions hold it for `dialogExpiry` (5 minutes), then end the turn. `-p` and Agent SDK apps bill without asking.
- Whether a subagent's Fable request shows the prompt is undocumented. Gate it with an `Agent(model:fable)` ask rule.
- Classifier fallback: biology → Opus 5, cyber → Opus 4.8 (from Fable and Opus 5.5). In subagents there is no pause to ask. Since v2.1.318, "Ask each time" makes the subagent fail with `Agent terminated early due to an API error`.
- Local observation 2026-11-21 (v2.1.330): a subagent stopped by a usage-limit 429 reports `failed` with `Agent terminated early due to an API error`. Its work is saved, and a `SendMessage` to it after the limit resets resumes it from its transcript. Don't spawn a replacement.

## Subagent frontmatter (re-read 2026-12-13)
- Fields: `name` (≤256 chars, no `:`), `description`, `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `autoCompactWindow` (≥100000, v2.1.296+), `skills`, `mcpServers`, `hooks`, `memory` (`user|project|local`), `background`, `omitClaudeMd` (v2.1.271+), `effort`, `isolation: worktree`, `color`, `initialPrompt` (`--agent` only), `experimental.cacheTtl` (`5m|1h`, v2.1.248+). Unknown fields are ignored silently; names are camelCase.
- `tools`: comma string or YAML list; omitted = inherit every tool available to subagents; nothing resolving = launch refused. For a whole MCP server the documented `tools` entry is `mcp__<server>__*`; a server name containing `__` needs the `__*` form (bare `mcp__reports__v2` matches none of its tools). A bare `mcp__<server>` in `tools` is undocumented (re-checked 2026-12-13 p2). `disallowedTools` accepts `mcp__<server>` or `mcp__<server>__*`, and `mcp__*` for all MCP. `disallowedTools` applies first, then `tools`. A specifier entry (`Bash(git push *)`) in `disallowedTools` removes the whole tool; block single commands with a settings deny rule, which applies to subagents too.
- (added 2026-12-13 p2) The only parenthesized `tools` entry documented is `Agent(type, …)`, and in a subagent definition its type list is ignored (it works only for `claude --agent`). A `Bash(<command>)` specifier in `tools` as a per-agent pre-approval is undocumented.
- (added 2027-01-01) A path in `tools` is no limit: an agent with `tools: Read, Edit(a.txt)` also edited `b.txt` (local observation, CLI 2.1.358, `--agents`, `acceptEdits`; undocumented, and not tried with an agent file). A `PreToolUse` hook on `Edit|Write|NotebookEdit` in the agent's own frontmatter can refuse other paths, and runs only while that agent runs (local observation). It doesn't cover Bash writes, and is skipped where the folder isn't trusted and in `-p` runs of project agents.
- `mcpServers`: names of configured servers (share the parent connection) or inline `.mcp.json`-schema definitions (stdio/http/sse/ws), connected at subagent start and disconnected when the last user finishes. Inline servers in project `.claude/agents/` need folder trust (v2.1.238+). Inline definition keeps a server out of the main conversation's context. Ignored for plugin agents.
- `skills`: full content preloaded, first 32 distinct names; `disable-model-invocation: true` skills can't be preloaded; unlisted skills stay invocable via Skill unless `Skill` is removed. Whether a preloaded skill's `allowed-tools` applies inside the subagent is undocumented (re-checked 2026-12-13 p2).
- `maxTurns`: on reaching it the output is marked partial (v2.1.246+) and the subagent is resumable. No wall-clock run limit is documented on sub-agents.md.
- `permissionMode`: `default|acceptEdits|auto|dontAsk|bypassPermissions|plan`, `manual` = `default`. Ignored for plugin agents.
- `background: true` keeps the agent in the background even when Claude is asked to wait; custom subagents already start in the background by default.
- `isolation: worktree` branches from the default branch unless `worktree.baseRef` is `"head"` (re-read 2026-12-29); the worktree can be removed if unchanged.
- `hooks`: scoped to the agent (registered only while it runs, removed when it finishes); `Stop` becomes `SubagentStop`. Project agent hooks need workspace trust of the agent file's folder; `-p` is not trusted; a parent folder's trust doesn't count; untrusted = agent runs, hooks skipped with a debug-log error. User-level `~/.claude/agents/` and `--agents` definitions are exempt. Whether a frontmatter hook also sees other agents' calls while it is registered is undocumented.
- `color`: `red|blue|green|yellow|purple|orange|pink|cyan`.

## Permission modes (re-read 2026-12-13)
- Unset `permissionMode` inherits the main mode.
- Main in `bypassPermissions`, `acceptEdits` or auto: the subagent runs in the main mode; its own value is ignored. Under auto the classifier uses the main conversation's block and allow rules and reviews the finished subagent's work and report.
- Main in `plan`: the subagent stays in plan (teammates excepted); with `dontAsk`, prompts become denials.
- Main in `default` or `dontAsk`: the declared mode applies, except `bypassPermissions` (v2.1.267+) and `auto` when unavailable.
- `dontAsk` auto-denies calls that would prompt; explicitly allowed tools still work.
- Foreground subagents pass permission prompts through to the user. Background subagents surface each prompt in the main session naming the subagent; Esc denies that one call without stopping it; a session-length grant applies to the whole session. Nothing documents an auto-deny for background prompts outside `dontAsk`.
- `permissions.allow` rules apply to the whole session, subagents included. Enforce read-only with `tools`/`disallowedTools`, not the mode.
- (added 2027-01-01, permission-modes.md) Protected paths: a write under `.claude/`, skills included, is prompted in `default` and `acceptEdits`, decided by the classifier in auto, denied in `dontAsk` and allowed in `bypassPermissions`. `permissions.allow` rules don't pre-approve it. Files in `.claude/worktrees/<name>/` are excepted, but a `.claude/` folder inside that worktree is still protected (local observation, CLI 2.1.358, `acceptEdits`).

## Permission rules for Bash (added 2026-12-13 p2, permissions.md and settings.md)
- Order: deny, then ask, then allow; first match wins; specificity doesn't change the order. A matching ask rule prompts even when a narrower allow also matches.
- Exact rule (no `*`) matches one command: `Bash(npm run build)` does not match `npm run build --watch`.
- `*` matches any text including spaces; everything before the first `*` is literal. A trailing ` *` also matches the bare command (only when it is the rule's sole wildcard). `Bash(ls *)` needs the space; `Bash(ls*)` matches `lsof`.
- `:*` is an equivalent trailing-wildcard spelling (`Bash(ls:*)` = `Bash(ls *)`), recognized only at the end; not marked deprecated; the permission dialog writes the space form.
- Compound commands split on `&&`, `||`, `;`, `|`, `|&`, `&`, newlines; every subcommand must be allowed or read-only (`cd` inside working dirs, `tail`, `grep`, … are read-only). Deny/ask apply if any subcommand matches, including inside subshells and `$(…)`. A dangling `&&`/`||` makes the command unparseable for allow matching.
- Stripped before matching: `timeout`, `time`, `nice`, `nohup`, `stdbuf`, `command`, `builtin`, `noglob`, flagless `xargs`. Environment assignments: allow rules match past only "certain known-safe variables" (list unpublished; `NODE_ENV` is the example); deny/ask rules match past any leading assignment.
- Not stripped: `npx`, `direnv exec`, `devbox run`, `mise exec`, `docker exec`, so `Bash(npx *)` approves any package and arguments. Write runner + inner command exactly.
- Redirects: the rule allows the command, not the target; `> file` targets are checked against Edit rules, protected paths and working dirs; `/dev/null` and fd forms such as `2>&1` aren't checked.
- Bash rules aren't a security boundary (`/usr/bin/x`, `sh -c` evade them); use sandboxing or a PreToolUse hook for that.
- `permissions.allow` lists merge across managed, CLI, local, project and user settings (unless `allowManagedPermissionRulesOnly`), so a broad allow in any file covers narrower rules elsewhere. Project `.claude/settings.json` allow rules (and a git-tracked `settings.local.json`) apply only after workspace trust; deny/ask apply regardless.

## Hook approvals (added 2026-12-13 p2, hooks.md and permissions.md)
- PreToolUse output: `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow|deny|ask|defer","permissionDecisionReason":"…","updatedInput":{…},"additionalContext":"…"}}`. Top-level `decision`/`reason` are deprecated for this event.
- `"allow"` skips the prompt except for actions no mode auto-approves and network-path reads; deny and ask rules are still evaluated after it. Across hooks: deny > defer > ask > allow. Exit 2 blocks before rules are evaluated, overriding allow rules.
- Auto mode (v2.1.345+): an `"allow"` from a PreToolUse or PermissionRequest hook in a skill, command or subagent is ignored; such hooks can still deny. A hook in a settings file keeps its allow, and that allow can skip the classifier.
- Plan mode: a hook `"allow"` has no effect on non-read-only calls.
- Hook input carries `agent_id` and `agent_type` when the hook fires inside a subagent, so a settings-file hook can scope an allow to one agent type. This is the only agent-scoped pre-approval that survives auto mode (inferred from the documented pieces).
- Skill `allowed-tools`: in the main conversation the grant clears at the next user message; auto mode's classifier can still block a listed Bash command; a project skill's grant applies even in untrusted `-p`.

## Tools, background and forks (re-read 2026-12-13 unless marked)
- Removed from every subagent: `Agent` at the depth limit, `AskUserQuestion`, `EndConversation`, `EnterPlanMode`, `ExitPlanMode` (unless `plan`), `propose_skills`, `ScheduleWakeup`, `WaitForMcpServers`, `Workflow`.
- Background subagents keep every MCP tool, `SubagentHandback` when they report through it, and Read, Grep, Glob, LSP, Bash, PowerShell, Edit, Write, NotebookEdit, WebFetch, WebSearch, TodoWrite, Skill, ToolSearch, Enter/ExitWorktree, Monitor, TaskStop, SendMessage, Artifact, List/SearchPlugins, List/SearchSkills, REPL. Other built-ins are dropped silently.
- Grep/Glob: sub-agents.md says a subagent on macOS, Linux and WSL "can also receive the Glob and Grep tools when the main conversation doesn't have them". tools-reference.md (read 2027-01-01) gives the condition: a subagent gets them back when it lists them in `tools` and leaves out `Bash`. That agrees with the 2026-11-21 claim, which this note called superseded on 2026-12-13. So an agent that lists Bash as well may not get them (inferred).
- (re-read 2026-12-13 p2) Bash timeout: default 2 min (`BASH_DEFAULT_TIMEOUT_MS`), ceiling 10 min (`BASH_MAX_TIMEOUT_MS`). At the timeout a foreground command is moved to the background, not stopped, unless it starts with `sleep`; with `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` or bare mode it stops instead. The stop signal and whether the process group is killed are undocumented. In an interactive session a background subagent's command can move to the background after 180 s.
- (re-read 2026-12-13 p2) Background commands: a command started by a foreground subagent stops when that subagent's run ends; one started by the main conversation or a background subagent keeps running after a final response until it exits, is stopped, or hits its time limit, and the background subagent is notified when it ends. Local interactive sessions have no background time limit; `-p`/SDK/CI/cloud: 30 min default (10 in text-prompt `-p`), 2 h max (v2.1.285+). When a `-p` run exits, background-subagent commands are stopped. Output: ~30,000 chars inline, file path + preview beyond; 5 GB kill.
- (added 2026-12-13 p2) `CLAUDE_CODE_SESSION_ID` is set in Bash, PowerShell, hook and stdio-MCP subprocesses; for Bash and hooks it equals the hook `session_id` and updates on `/clear`; `--resume <id>` gives the resumed ID; MCP servers keep their spawn-time ID. `/compact` behaviour and subagent inheritance are undocumented; local observation (2026-12-13): it changed across `/clear`, and a subagent's Bash saw the main session's value.
- Resume: `SendMessage` to a completed or TaskStop-ed subagent resumes it in the background under the same ID, keeping its original tool set and transcript. A subagent the user stopped with `x` doesn't auto-resume.
- Fork mode on by default; `CLAUDE_CODE_FORK_SUBAGENT=0` plus restart lets Claude wait; `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` makes Claude wait and disables background commands (re-read 2026-12-13).
- Final reports are scanned: imitated `<system-reminder>` tags get a backslash; permission-setting mentions get a `[harness: subagent output matched …` marker line.
- Carried over 2026-11-21: concurrency cap 64, or 32 on a machine with 4 GB of memory or less, from v2.1.349 (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` changes it; re-read 2026-12-29); startup context = own prompt, task, CLAUDE.md hierarchy, git status, preloaded skills.

## Skills (re-read 2026-12-13 for frontmatter, forks and allowed-tools; rest carried over)
- Frontmatter: `name`, `description` + `when_to_use` (1,536 chars combined), `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `background` (fork only, default true), `hooks`, `paths`, `shell`, `metadata`, `license`, `compatibility`.
- `allowed-tools` pre-approves listed tools once the skill is invoked; in the main conversation the grant clears at the next user message; for a session-long grant use settings allow rules. Auto mode's classifier can still block a listed Bash command. Project skills' `allowed-tools` apply even in an untrusted `-p` run. `${CLAUDE_SKILL_DIR}` and `${CLAUDE_PROJECT_DIR}` expand inside `allowed-tools` Bash rules.
- `context: fork` starts a fresh subagent of type `agent` with the skill as its prompt (not a conversation fork); background by default with the background tool set; `background: false` keeps the full tool set and waits.
- Keep SKILL.md under 500 lines; references one level deep; the skills page has the rest.

## Hooks (re-read 2026-12-13)
- Events: SessionStart, Setup, UserPromptSubmit, UserPromptExpansion, PreSkillShellCommand, PreToolUse, PermissionRequest, PermissionDenied, PostToolUse, PostToolUseFailure, PostToolBatch, Notification, MessageDisplay, SubagentStart, SubagentStop, TaskCreated, TaskCompleted, Stop, StopFailure, Interrupt, TeammateIdle, InstructionsLoaded, ConfigChange, CwdChanged, DirectoryAdded, FileChanged, WorktreeCreate, WorktreeRemove, PreCompact, PostCompact, PreModelSwitch, PostModelSwitch, Elicitation, ElicitationResult, SessionEnd.
- Settings, managed and plugin hooks on tool events fire inside subagents.
- `additionalContext` lands as a system reminder: SessionStart/SubagentStart at conversation start; UserPromptSubmit/Expansion with the prompt; Pre/PostToolUse, PostToolUseFailure, PostToolBatch next to the tool result; Stop/SubagentStop at turn end and the conversation continues. Phrase it as facts, not commands, or prompt-injection defenses may surface it to the user.
- Stop: fires when the main agent finishes (not on user interrupt; API errors fire StopFailure). `decision: "block"` + required `reason`, exit 2 (stderr as reason), or `additionalContext` all continue the turn. Input: `stop_hook_active`, `last_assistant_message`, `background_tasks`, `session_crons`. 8-consecutive-continuation cap (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`), reset by any tool call; exit early when `stop_hook_active` is true.
- SubagentStop: same decision control, aimed at the subagent; input adds `agent_id`, `agent_type`, `agent_transcript_path` (the subagent's own transcript under `subagents/`; `transcript_path` is the main session's), `last_assistant_message`; matcher = agent type name. It also fires for Claude Code's internal agents (prompt suggestions, `/btw`) with the session's agent name or an empty `agent_type`; a matcher that names agent types skips those, and an omitted matcher catches them. On v2.1.271+, a subagent that reports through `SubagentHandback` (provided in auto mode) leaves only its closing text in `last_assistant_message`; the report is `tool_input.message` on a PreToolUse/PostToolUse hook matched on `SubagentHandback` (hooks.md, 'SubagentStop input' and 'Agent', re-read 2026-12-21, CLI 2.1.353). The changelog says `last_assistant_message` now holds the report of an agent that reports through SubagentHandback, and that the hook can block such an agent; hooks.md still said otherwise on 2026-12-29. Observed 2026-12-30 on 2.1.358: it held the report ([claude-code-worktrees-and-hook-guards.md](claude-code-worktrees-and-hook-guards.md)).
- Path placeholders (hooks.md 'Reference scripts by path', 2026-12-21): `${CLAUDE_PROJECT_DIR}` = the directory the session started in (the worktree with `--worktree`; unchanged if Claude enters a worktree mid-session, while input `cwd` follows Claude). Prefer exec form (`args`) for placeholder paths; in shell form wrap the placeholder in double quotes. Handler fields: `type` (required), `if`, `timeout` (seconds), `statusMessage`, `once`; command adds `command`, `args`, `async`, `asyncRewake`, `shell`, `onFailure`. Claude never sees stderr from a hook that exits 0; it shows only in debug logging (hooks.md 'Exit code 0').
- PostToolUse: `decision: "block"` adds `reason` beside the result; `additionalContext`, `updatedToolOutput`. An `Edit|Write` matcher misses files rewritten by Bash or external processes; use an omitted matcher plus `git status --porcelain`, or FileChanged.
- FileChanged: matcher segments are literal filenames in the working directory (no regex); `watchPaths` for dynamic lists; no decision control; only `watchPaths` and `systemMessage` (a terminal notification) are read, so it can't give Claude context.
- Async: `async: true` (command hooks only) can't control Claude; results arrive next turn, or wait for the next user interaction when idle; `asyncRewake: true` wakes Claude on exit 2 with stderr as a reminder.
- Timeouts: command/http/mcp_tool 600 s, prompt 30 s, agent 60 s; UserPromptSubmit, Interrupt, Pre/PostModelSwitch 30 s; SessionEnd shares 1.5 s.
- Prompt and agent hooks are supported on PermissionDenied, PostToolBatch, Pre/PostToolUse, PostToolUseFailure, Stop, SubagentStop, TaskCompleted, TaskCreated, TeammateIdle, UserPromptExpansion, UserPromptSubmit. Agent hooks are experimental, run up to 50 turns, and the docs prefer command hooks for production.
- SessionStart details (re-read 2026-12-12): sources `startup|resume|clear|compact|fork`; plain stdout on exit 0 becomes context; exit 2 never blocks; outputs capped at 10,000 chars.
- Local observations carried over (2026-09-27): readers pinned to `Read, Grep, Glob, Bash, Skill, ToolSearch` listed only `Read, Bash, Skill` (plus `SubagentHandback`). The pin is still right: it is what keeps out web tools, MCP servers, `Agent`, `Write` and `Edit`. A PreToolUse exit 2 blocks subagent calls; `python3` exits 2 on a missing or unreadable script, so map a dedicated code to 2 (`.claude/hooks/git-guard.sh` uses 10).

## Workflows (carried over 2026-11-21)
- Saved in `.claude/workflows/` or `~/.claude/workflows/`, run as `/<meta.name>`, re-read with `/reload-skills`. Only the main conversation can call `Workflow`.
- Script rules: plain JS whose first statement is a literal `export const meta`. `Date.now()`, `Math.random()` and argless `new Date()` throw. `import()` fails.
- `agent()` takes `schema` (5 retries, `MAX_STRUCTURED_OUTPUT_RETRIES`). It resolves to `null` when stopped.
- Limits: 16 concurrent agents (`CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`, 1–256), 4,096 items per `parallel()` or `pipeline()`, 1,000 agents per run, no mid-run input.
- Agents follow the normal subagent permission-mode rules, not a fixed `acceptEdits`. Resume works within the same session.

## Output styles, /loop and Monitor (carried over 2026-11-21)
- Output styles reach the main conversation and forks only. A switch applies from the next message (v2.1.251+). Style files are read at startup, so new or edited ones need a restart.
- `/loop` self-paces through `ScheduleWakeup` (`stop: true` ends it). `.claude/loop.md` sets the default prompt (25,000 bytes); edits apply on the next iteration.
- Monitor deadline: 5 minutes default, 30 maximum, 10 under `-p`. On Bedrock, Agent Platform, Foundry or with telemetry off, it needs v2.1.310+.

## Reload behavior (carried over 2026-11-21)
- The docs say `.claude/agents/` and `~/.claude/agents/` are watched and the next delegation uses an edited file, with no restart. Exceptions: `--add-dir` agent directories and `--disable-slash-commands` sessions.
- Local observation, more than once (last on v2.1.282): edited agent bodies stayed stale mid-session. Smoke-test after any agent change, and restart if it is stale.
- The `/agents` wizard is gone after v2.1.197.

Primary sources:
- https://code.claude.com/docs/en/sub-agents.md
- https://code.claude.com/docs/en/skills.md
- https://code.claude.com/docs/en/hooks.md
- https://code.claude.com/docs/en/hooks-guide.md
- https://code.claude.com/docs/en/permissions.md
- https://code.claude.com/docs/en/permission-modes.md (read 2027-01-01)
- https://code.claude.com/docs/en/settings.md
- https://code.claude.com/docs/en/tools-reference.md (Glob and Grep re-read 2027-01-01)
- https://code.claude.com/docs/en/env-vars.md
- https://code.claude.com/docs/en/interactive-mode.md
- https://code.claude.com/docs/en/model-config.md
- https://code.claude.com/docs/en/workflows.md
- https://code.claude.com/docs/en/output-styles.md
- https://code.claude.com/docs/en/scheduled-tasks.md
- https://code.claude.com/docs/en/changelog.md

Unverified:
- Whether a preloaded skill's `allowed-tools` applies inside a subagent.
- Whether a `Bash(<cmd>)` entry in a subagent's `tools` pre-approves or restricts anything.
- Whether a subagent-frontmatter hook fires on other agents' or the main conversation's calls while the subagent runs.
- Whether a bare `mcp__<server>` in `tools` (server name without `__`) matches that server's tools; the documented form is `mcp__<server>__*`.
- Which environment variables count as "known-safe" prefixes for allow rules.
- The signal and process-group scope when a Bash command is stopped.
- `CLAUDE_CODE_SESSION_ID` across `/compact` and in subagent Bash (local observation only).
- Whether an exact project rule such as `Bash(npm run build)` matches a command a background subagent starts with `run_in_background`.
- Whether a subagent's per-call `fable` shows the usage-credits consent prompt.
- Whether a skill's `paths:` activates inside a subagent.
- The version at which plan mode began overriding a subagent's `permissionMode`, and when `manual`, the 32-skill cap and the 256-character name cap arrived.
- `agent()` `agentType`, `effort`, `isolation` and full-ID `model`.
- Whether a `Task` hook matcher fires, and the v2.1.198 background-default version.
- Fable per-token pricing (the 2026-09-27 figures were for Fable 5.1 and were not re-checked).

Verification targets: `claude --version`; an exact Bash allow rule against the same command with an env prefix, `2>&1`, `| tail` and a trailing argument; a settings-file PreToolUse hook keyed on `agent_type` under Manual and auto mode; a frontmatter-hook `"allow"` being ignored in auto mode; `/tasks` model and effort per agent; the effective tool list of a background subagent with an `mcp__<server>__*` entry; a background subagent's prompt surfacing in the main session; Stop-hook continuation with `stop_hook_active`; agent reload after an edit; the Agent tool's `model` enum and `effort` parameter in the live schema; subagent behavior under plan mode; whether `CLAUDE_CODE_FORK_SUBAGENT` is set; a SubagentStop payload on the current build.
