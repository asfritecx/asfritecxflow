# Deploy the asfritecxflow kit into a project (Codex)

**This is a run-once bootstrap runbook.** It installs the Codex skill, the ten house custom agents and the Codex rule twins. It does not replace or modify the Claude install; run `DEPLOY.md` too if the project uses both runtimes. Whoever runs it deletes the kit folder at the end. With both runtimes, finish this runbook before step 10 of `DEPLOY.md` (the edit stop and the cleanup).

## What gets installed where

| Kit path | Installs to | Notes |
|---|---|---|
| `codex/skills/asfritecxflow/` | `.agents/skills/asfritecxflow/` | `SKILL.md` (kickoff, router, Project routing table, delegation, review, finish), `agents/openai.yaml`, `references/` with the kickoff, the brief contract, principles, review gate, the knowledge-proposals procedure, a single `playbooks.md` and the authoring guides, `release-types.md`, and the script `check-glossary.py`. |
| `codex/agents/*.toml` | `.codex/agents/` | The ten house agents. Tiers are in each TOML and in `references/subagent-best-practices.md` § Roster policy. |
| `codex/agent-rules/` | `docs/agent-rules/` | `INDEX.md` plus the Codex twins of the three Claude rules. Codex agents read these explicitly. |
| `knowledge/` | `docs/agent-knowledge/` | Shared with the Claude install, including `PROPOSALS.md` (the proposals inbox), `open-suggestions.md` (suggestions the user hasn't answered), `release-profile.md` (a template that `release-guardian` turns into the project's own at the first release; it keeps its check scripts beside it) and the project glossary. Skip it if `DEPLOY.md` already installed it. |
| `codex/glossary/workflow.md` | `docs/agent-knowledge/glossary/workflow.md` | Only for a Codex-only install: the glossary's workflow area, pointing at the Codex files. |

There is no `.codex/agent-memory/` and no run-ledger directory. Per-agent memory is retired: agents propose knowledge-note updates, the parent files each one in `docs/agent-knowledge/PROPOSALS.md` by hand (Codex has no capture hook), and then applies, rejects or defers it. Multi-phase runs keep their state in `docs/runs/<YYYY-MM-DD-slug>/` (see `references/playbooks.md`).

## Step 0: inspect and choose a path

Inspect `git status --untracked-files=all` and keep the list of files the user has open work in, the source-file count, the current `AGENTS.md`, and any existing `.agents/skills`, `.codex/agents` and `docs/agent-rules`. Confirm whether the target is:

- **Greenfield:** install the ten house agents only.
- **Existing project:** install the house agents, then add domain experts for stable subsystems that have canonical guidance and code.

Never overwrite an existing skill, agent or rule silently. Back it up, merge deliberately, or stop. An older install has a `leak-check.py` among the skill's scripts: delete it, because nothing uses it any more, and rewrite the `allow` lines of a filled release profile as plain lines under "What may go out".

Ask once, too (skip it if `DEPLOY.md` already asked): **"When a longer job has several phases, may each finished phase be committed to that job's own branch without asking?"** On a yes, Step 4 adds one line to `AGENTS.md`. Otherwise nothing is committed until the user asks.

## Step 1: verify models

The TOMLs carry these tiers:

| Agents | `model` / `model_reasoning_effort` |
|---|---|
| `code-digester`, `research-specialist`, `skill-auditor`, `asfritecxflow-sync`, `bulk-editor`, domain experts | `gpt-6-luna` / `max` |
| `code-developer` | `gpt-6-sol` / `medium` |
| `code-reviewer`, `adversarial-reviewer` | `gpt-6-sol` / `high` |
| `release-guardian` | `gpt-6-sol` / `xhigh` |
| `deep-analyst` | `gpt-6-astra` / `high` |

Confirm every slug is available in the installer's Codex model registry. If one is not, stop and ask the user for a replacement; do not silently inherit or substitute. When you change a tier, update the TOML, the Roster policy table in `references/subagent-best-practices.md` and the tier sentence in `SKILL.md` § Delegate deliberately. Codex tiers diverge from the Claude roster on purpose; don't mirror them.

## Step 2: copy the baseline

From the target project root (add `.claude/worktrees/` to the project's `.gitignore`, and to the ignore lists of its linter, test runner and image build when they don't follow it: both runtimes keep each run's working folder there):

```bash
mkdir -p .agents/skills .codex/agents docs/agent-rules docs/agent-knowledge
cp -R asfritecxflow/codex/skills/asfritecxflow .agents/skills/
cp asfritecxflow/codex/agents/*.toml .codex/agents/
cp asfritecxflow/codex/agent-rules/*.md docs/agent-rules/
# only if DEPLOY.md did not already install it:
cp -R asfritecxflow/knowledge/. docs/agent-knowledge/
# only for a Codex-only install (no .claude/ folder):
cp asfritecxflow/codex/glossary/workflow.md docs/agent-knowledge/glossary/workflow.md
```

When the project already has a glossary, an inbox with entries or a filled release profile, keep them: copy the knowledge folder with `cp -Rn` (some platforms exit non-zero when it skips a file, so check the result with `ls`). Skip the `workflow.md` line only when `docs/agent-knowledge/glossary/workflow.md` was there before that copy. Otherwise run it, or the glossary check in Step 5 fails on the Claude paths.

## Step 3: external-tool boundaries (recommended)

The TOMLs restrict web and MCP use by instruction only: readers and writers are told not to use web or external tools, and `research-specialist` is the only research tier. Codex has no universal per-agent allowlist for every hosted tool or connector. To harden this:

1. List the effective user, project and plugin MCP servers.
2. In each non-research agent TOML, append one disabled table per effective server at the **end** of the file (keys after a table header belong to that table). Keep the non-secret transport fields, because Codex validates disabled entries too:

   ```toml
   [mcp_servers."stdio-server"]
   command = "server-command"
   args = ["arg-one"]
   enabled = false
   ```

   Never copy literal tokens, secret headers or secret environment values into the repository.
3. Leave `research-specialist` with the research sources it needs. A domain expert added later gets the disabled tables, too.
4. Repeat this step when the project's MCP configuration changes.

## Step 4: fill the placeholders

- `.agents/skills/asfritecxflow/SKILL.md` § Project routing: point each domain at its `AGENTS.md`, project skills and installed expert. Keep it an index, not a copy of the domain rules. A greenfield project lists only stable project-wide guidance.
- `<your typecheck>`, `<your lint>`, `<your unit tests>`, `<your integration tests>` in the skill: the project's real commands. A project without integration tests removes the sentences that name them.
- Only when the user said yes to it in Step 0, add this line to the root `AGENTS.md`: `On a multi-phase run, commit each closed phase to the run's own branch without asking. Pushes, pull requests and merges wait for the user.`
- Show the user this line for the root `AGENTS.md`, and add it when they agree (skip it if `DEPLOY.md` already did): `Everything that becomes public (a release, a package, a deploy, a push to a public repository, text in a public place) goes through the `asfritecxflow` release playbook: `release-guardian` checks it, I say yes, and it publishes.`
- **Standing invariants, in one place.** Add a `## Standing invariants` section to the root `AGENTS.md`, one line per invariant: the handful that must hold on every change. The three agent TOMLs and the review gate point to it and hold no copy. If the project also runs Claude Code with a `CLAUDE.md`, that file starts with `@AGENTS.md` so both runtimes read the same list.
- `grep -rn '<your ' .agents .codex docs/agent-rules docs/agent-knowledge` lists what is left.
- **Seed the glossary** (existing projects): start the skill with "Seed the project glossary. For each area of the project, list its own names, the engineering terms it relies on, the words its screens and messages use, and the pairs that are easy to confuse." One reader per area returns the terms with `path:line`; the parent condenses each report into `docs/agent-knowledge/glossary/<area>.md`, adds the area's row and Phrasebook lines to `docs/agent-knowledge/glossary.md`, and has a different reader check each area file against the code. Skip this if the Claude install already seeded it. A greenfield project keeps the workflow area and lets the glossary grow at each kickoff.
- **Domain experts** (existing projects): follow `references/domain-expert-template.md`, add the TOML under `.codex/agents/<prj>-<domain>-expert.toml`, and add its Project routing row, its Roster policy row and its note under `docs/agent-knowledge/domain/`.

## Step 5: validate and restart

1. Run the official skill validator on `.agents/skills/asfritecxflow`.
2. Parse every `.codex/agents/*.toml` and check the required fields (`name`, `description`, `developer_instructions`), names, models, effort and sandbox (`read-only` for readers and reviewers, `workspace-write` for `code-developer`, `bulk-editor` and `release-guardian`).
3. Run an ephemeral fresh session with `--strict-config`; plain TOML parsing cannot detect an incomplete MCP transport definition.
4. Run `git diff --check` and confirm only intended files changed. Run `python3 .agents/skills/asfritecxflow/scripts/check-glossary.py .`; it must end with `problems: 0`. Tell the user about their own list of words that must never go out, `~/.config/release-guardian/private-words.txt`, one per line, with words for one project alone in `private-words/FOLDER.txt` beside it, named like the project's folder; never ask for those words in the conversation.
5. Start a fresh Codex session so the project custom agents are discovered.
6. Smoke-test one reader, `research-specialist` against `docs/agent-knowledge/research/`, one writer in a disposable fixture, `code-reviewer` on a small delta, and any domain expert.
7. Negative-test a read-only mutation attempt and a non-research external-tool attempt.

## Optional SessionStart reminder

Codex supports project `SessionStart` hooks, but project hooks need a trust review and changed hooks are skipped until trusted. Add one only if the project wants a persistent reminder, for example:

```text
asfritecxflow: kick off first (plain summary, glossary in docs/agent-knowledge/glossary.md) and change no file before the user's OK, however small the job, then route to a playbook; the parent owns scope, decisions and the final answer; brief bounded agents; review every code-changing wave; shared knowledge in docs/agent-knowledge (agents propose, file each proposal in PROPOSALS.md, dispose of every one)
```

Don't disable the project's whole hook feature just to avoid a trust prompt.

The hooks in `hooks/` are Claude Code hooks. The proposals inbox has no Codex hook: the parent files each proposal by hand (`references/knowledge-proposals.md`). The git guard is a `PreToolUse` hook. In Codex the same ban (no stash, restore, reset or `checkout --` in a shared tree) stays instruction-only, through `docs/agent-rules/worktree-agent-dispatch.md`. So does the rule that every change is made in a worktree, which the edit stop enforces in Claude Code. That nothing becomes public past `release-guardian` is an instruction in both.

## Cleanup

When the project uses both runtimes, skip this section: step 11 of `DEPLOY.md` does the cleanup and the commit for both.

```
rm -rf asfritecxflow
```

Nothing installed depends on the kit folder. Then commit the install when the user agrees: a worktree holds only what is committed, so the first run would open one without these skills, rules and notes. Commit on the main branch, and stage the installed paths by name. A file that was already on the list from Step 0 holds the user's own work, too: ask before you commit it.
