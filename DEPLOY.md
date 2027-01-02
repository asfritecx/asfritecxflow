# Deploy the asfritecxflow kit into a project (Claude Code)

**This is a run-once bootstrap runbook. Whoever runs it (a human or an AI agent) deletes the whole `asfritecxflow/` folder at the end (Cleanup).** For Codex, follow `DEPLOY-CODEX.md` instead or as well.

The kit installs the `asfritecxflow` skill, the shared `house-agent-contract` skill, ten house agents, five rules (three workflow rules plus `anthropic-best-practices.md` and `claude-md.md`) and a `docs/agent-knowledge/` scaffold into a project, with a proposals inbox, the hook that fills it, and a project glossary that every kickoff reads. The git guard hook and the edit stop are optional. There are **two paths**: a greenfield repo needs only the baseline; an existing codebase also gets domain experts. If you are an AI agent running this, do Step 0, then that path's steps in order.

## What gets installed where

| Kit path | Installs to | Notes |
|---|---|---|
| `skills/asfritecxflow/` | `.claude/skills/asfritecxflow/` | Kickoff, router, contracts, roster; `references/` holds the kickoff, the brief contract, review gate, principles, the knowledge-proposals procedure, how a run uses a worktree, how to check each type of release, and ten playbooks; `scripts/check-glossary.py` checks the glossary's paths. |
| `skills/house-agent-contract/` | `.claude/skills/house-agent-contract/` | Preloaded into every read-only agent via `skills:`. Not user-invocable. |
| `agents/*.md` | `.claude/agents/` | Ten house agents (see README roster). |
| `rules/*.md` | `.claude/rules/` | `agents-roster.md` is the only model/effort tier table. `anthropic-best-practices.md` loads on any `.claude/` file and sends the change to the current Anthropic docs page first. `claude-md.md` loads on `CLAUDE.md` and keeps it short. |
| `knowledge/` | `docs/agent-knowledge/` | Shared advisory notes that agents propose and the main thread applies. Replaces per-agent memory. Includes `PROPOSALS.md`, the proposals inbox, `open-suggestions.md`, the list of suggestions the user hasn't answered, `release-profile.md`, a template that `release-guardian` turns into the project's own at the first release (it keeps its check scripts beside it), and the project glossary (`glossary.md` plus one file per area under `glossary/`). |
| `hooks/knowledge-proposal-capture.*`, `hooks/proposals-pending.sh`, `hooks/run-capture-tests.py` | `.claude/hooks/` | Knowledge-proposals inbox: files each agent's proposals in `docs/agent-knowledge/PROPOSALS.md` when it stops (the copy of the worktree under `.claude/worktrees/` that its session is in, otherwise the main folder's), and shows the pending count of every worktree at session start. Needs `python3`. |
| `hooks/git-guard.*`, `hooks/run-guard-tests.sh`, `hooks/cases.txt` *(optional)* | `.claude/hooks/` | Git guard: blocks stash / restore / reset / `checkout --` and similar in a tree other agents share. |
| `hooks/worktree-only.*`, `hooks/run-edit-stop-tests.py` *(optional)* | `.claude/hooks/` | Edit stop: refuses an Edit or a Write to a file of the main checkout, so every change is made in a worktree. Notes under `docs/agent-knowledge/` and files that git ignores stay allowed. |

README.md, LICENSE and `codex/` are not installed by this runbook.

---

## Step 0: pick the path

- Quick signals: `git log --oneline | head` (shallow or empty history suggests greenfield) and a count of source files.
- Confirm with the user: **"Is this a greenfield project (little or no code yet), or an existing codebase you want domain experts for?"**
- Ask once, too: **"Install the optional git guard hook?"** It needs `python3` (its test runner also needs `jq` and git 2.28 or newer) and blocks the listed git commands for you and every agent; you can still run them yourself with `! git …`.
- Ask once, too: **"The workflow makes every change in a separate working folder (a git worktree), so your own folder stays clean. Install the optional edit stop, which refuses an edit in your own folder?"** It needs `python3`, and a git repository with at least one commit; without them it lets every edit through. It is installed last (Path A step 10), because it would refuse the rest of this install.
- Ask once, too: **"When a longer job has several phases, may each finished phase be committed to that job's own branch without asking?"** On a yes, step 7 adds one line to `CLAUDE.md`. Otherwise nothing is committed until the user asks.

---

## Path A: greenfield (baseline only)

0. **Look first.** Write down which files the user has open work in: `git status --porcelain --untracked-files=all > "$(git rev-parse --git-path workflow-install.txt)"`. The file lies inside git's own folder, so it is never committed and a later session finds it; step 11 needs it. If the repository has no commit yet and holds files of the user's, ask them to commit those first: a worktree holds only what is committed. Without a git repository, skip this step. If the folder isn't on the main branch, ask the user where the install should go. Run `git check-ignore .claude/skills/x docs/agent-knowledge/x`: when it prints a path, the project ignores that folder, so a worktree would never have the workflow. Ask the user before you change that rule.
1. **Pre-flight.** The install is made in this folder, not in a worktree, until step 11 commits it. `mkdir -p .claude/skills .claude/agents .claude/rules docs/agent-knowledge`. Add `.claude/worktrees/` to the project's `.gitignore`, and to the ignore lists of its linter, test runner and image build when they don't follow `.gitignore`: each run's working folder lies there. If any target file already exists (`.claude/skills/asfritecxflow/`, a same-named agent or rule, `docs/agent-knowledge/INDEX.md`, `docs/agent-knowledge/glossary.md`, `docs/agent-knowledge/PROPOSALS.md`), back it up or ask; the copies below overwrite. An older install has a `leak-check.py` among the skill's scripts: delete it, because nothing uses it any more, and rewrite the `allow` lines of a filled release profile as plain lines under "What may go out".
2. **Install skills.** `cp -R asfritecxflow/skills/asfritecxflow asfritecxflow/skills/house-agent-contract .claude/skills/`
3. **Install agents.** `cp asfritecxflow/agents/*.md .claude/agents/`
4. **Install rules.** `cp asfritecxflow/rules/*.md .claude/rules/`
5. **Install the knowledge scaffold.** `cp -R asfritecxflow/knowledge/. docs/agent-knowledge/`. When the project already has a glossary, an inbox with entries or a filled release profile, keep them: use `cp -Rn` instead, then add what is new in the kit's `INDEX.md` by hand.
5b. **Install the knowledge-proposals inbox hook.**
   - `mkdir -p .claude/hooks && cp asfritecxflow/hooks/knowledge-proposal-capture.sh asfritecxflow/hooks/knowledge-proposal-capture.py asfritecxflow/hooks/proposals-pending.sh asfritecxflow/hooks/run-capture-tests.py .claude/hooks/`
   - Merge the three entries from `asfritecxflow/hooks/proposals-settings-snippet.json` into `.claude/settings.json` under `hooks.SubagentStop`, `hooks.PostToolUse` and `hooks.SessionStart` (keep any existing entries).
   - Test it: `python3 .claude/hooks/run-capture-tests.py` must end with `all capture cases passed`.
   - It needs `python3`. Without it the hook does nothing, and the main thread files each proposal in `docs/agent-knowledge/PROPOSALS.md` by hand.
6. **Optional git guard** (only if the user said yes in Step 0).
   - `mkdir -p .claude/hooks && cp asfritecxflow/hooks/git-guard.sh asfritecxflow/hooks/git-guard.py asfritecxflow/hooks/run-guard-tests.sh asfritecxflow/hooks/cases.txt .claude/hooks/`
   - Merge the entry from `asfritecxflow/hooks/settings-snippet.json` into `.claude/settings.json` under `hooks.PreToolUse` (keep any existing entries).
   - Test it: `bash .claude/hooks/run-guard-tests.sh .claude/hooks/cases.txt` must end with `fail=0`.
7. **Fill the placeholders.**
   - Show the user this line for the root `CLAUDE.md` (`AGENTS.md` when the Codex mirror is installed too), and add it when they agree. Without it, a plain "publish it" can miss the workflow: `Everything that becomes public (a release, a package, a deploy, a push to a public repository, text in a public place) goes through the `asfritecxflow` release playbook: `release-guardian` checks it, I say yes, and it publishes.`
   - `.claude/skills/asfritecxflow/SKILL.md` Skill map: replace the `<your domain A>` / `<your domain B>` rows with the project's real skills (often just the research row at first).
   - **Standing invariants, in one place.** Add the section below to the root `CLAUDE.md`, one line per invariant. The agents and the brief reference point to it and hold no copy, so this is the only list to fill.
     - No `CLAUDE.md` and no `AGENTS.md`: create `CLAUDE.md` with the section.
     - `AGENTS.md` and no `CLAUDE.md`: Claude Code reads `AGENTS.md` only while no `CLAUDE.md` exists. Either put the section in `AGENTS.md`, or create `CLAUDE.md` with `@AGENTS.md` as its first line and the section below it.
     - `CLAUDE.md` exists: show the user the section and add it when they approve. It is their file.
     - The Codex mirror is installed too (`DEPLOY-CODEX.md`): put the section in `AGENTS.md` only, and make `@AGENTS.md` the first line of `CLAUDE.md`, so both runtimes read one list.

     ```markdown
     ## Standing invariants

     Every change must hold these. Reviewers check each one on every delta.

     - **<Invariant name>.** <The rule and its owning file or helper, for example "all writes to <table> go through <helper> in <path>">.
     ```

     Typical candidates: the single choke point for a sensitive mutation, authorization boundaries, secret handling, input validation at the API edge, caching rules for per-user data, timezone and date rules, and what must never reach a log or a third party. Keep it to what must hold on EVERY change; domain detail belongs in skills. A project with no invariants yet leaves the section out, and the reviewers say so in their reports.
   - `<your typecheck>`, `<your lint>`, `<your unit tests>`, `<your integration tests>` in the skill: the project's real commands. A project without integration tests removes the sentences that name them.
   - Only when the user said yes to it in Step 0, add this line to the root `CLAUDE.md` (`AGENTS.md` when the Codex mirror is installed too): `On a multi-phase run, commit each closed phase to the run's own branch without asking. Pushes, pull requests and merges wait for the user.`
   - `grep -rn '<your ' .claude docs/agent-knowledge` and `grep -n '<Invariant' CLAUDE.md AGENTS.md` list what is left.
8. **Models.** Agents ship with aliases (`model: opus`; `model: fable` for `deep-analyst`) and explicit `effort:`. To hold a tier regardless of the session's model, pin full model IDs and update `.claude/rules/agents-roster.md`, which explains the tradeoff.
9. **Restart** the session so the new agents, skills and hooks register, then smoke-test: dispatch `code-digester` on one small file and check its report ends with `CITATION_CHECK: pass`. Then run `python3 .claude/skills/asfritecxflow/scripts/check-glossary.py .`; it must end with `problems: 0`. Tell the user about their own list of words that must never go out, `~/.config/release-guardian/private-words.txt`, one per line, with words for one project alone in `private-words/FOLDER.txt` beside it, named like the project's folder; never ask for those words in the conversation.
10. **Optional edit stop, last** (only if the user said yes in Step 0). From its registration on, an edit in this folder is refused, so finish everything else first: the steps above, Path B's own steps, and `DEPLOY-CODEX.md` when the project uses both runtimes.
   - `cp asfritecxflow/hooks/worktree-only.sh asfritecxflow/hooks/worktree-only.py asfritecxflow/hooks/run-edit-stop-tests.py .claude/hooks/`
   - Test it: `python3 .claude/hooks/run-edit-stop-tests.py` must end with `0 wrong`. It takes about 15 seconds and needs git 2.28 or newer.
   - Merge the entry from `asfritecxflow/hooks/worktree-only-settings-snippet.json` into `.claude/settings.json` under `hooks.PreToolUse` (keep any existing entries).
   - See it work: try to change one tracked file of the project with the Edit tool. It must answer `EDIT STOPPED`. If the change goes through, undo it with Edit, restart the session and try again. In a repository without a commit it stays open until step 11 has made the first one, so try it after that.
11. **Clean up** (below), then **commit the install** when the user agrees. A worktree holds only what is committed, so the first run would open one without these skills, rules and notes.
   - Stage by name, never with `git add -A`: `.claude/`, `docs/agent-knowledge/`, `.gitignore`, and `CLAUDE.md`, `AGENTS.md` and any other file that the install changed, such as an ignore list (with `DEPLOY-CODEX.md` also `.agents/`, `.codex/` and `docs/agent-rules/`). Leave out `.claude/settings.local.json`.
   - Compare what is staged (`git diff --cached --name-only`) with the list from step 0 (`cat "$(git rev-parse --git-path workflow-install.txt)"`). A file on both holds the user's own work, too: show it to them and ask before you commit it. Delete the list after the commit.
   - Commit on the main branch, or have the user merge it there before the first run: every run starts from the main branch.
   - Without a git repository there is nothing to commit, and the workflow runs in the folder itself.
12. **Later, as subsystems emerge:** add a `<prj>-<domain>-expert` per major subsystem (see Path B step 3), then restart. The glossary starts with the workflow's own terms and grows at every kickoff; seed an area in one go when it has enough code to name (see Path B step 5b).

---

## Path B: existing project (baseline plus domain experts)

1. **Ask which domains to cover first** ("Which subsystems do you want dedicated expert agents for?", for example `billing`, `auth`). Map each to its code and, if one exists, its skill under `.claude/skills/<domain>/`.
2. **Do Path A steps 0–9.**
3. **Branch a domain expert per chosen domain.** Pick a short project prefix `<prj>` (for example `shop`, `api` or `app`) and reuse it. For each domain, either:
   - **Guided (recommended):** dispatch `asfritecxflow-sync`. It reads `.claude/skills/asfritecxflow/references/domain-expert-template.md` plus the domain's skill and code, and returns the new agent file, its `docs/agent-knowledge/domain/<domain>.md` note, and the Skill map, roster and `docs/agent-knowledge/INDEX.md` edits. Apply them (a `bulk-editor` pass works well).
   - **By hand:** copy the template to `.claude/agents/<prj>-<domain>-expert.md`, fill every `<…>` placeholder, and add its Skill map row, its row in `.claude/rules/agents-roster.md` and its domain note.
4. **Restart** so the experts register.
5. **Digest the codebase.** Invoke `/asfritecxflow` with an investigation task; it fans out `code-digester` and the new experts. Their knowledge-note proposals land in `docs/agent-knowledge/PROPOSALS.md`; validate each, then apply, reject or defer it (agents propose; the main thread applies).
5b. **Seed the glossary.** Invoke `/asfritecxflow` with: "Seed the project glossary. For each area of the project, list its own names, the engineering terms it relies on, the words its screens and messages use, and the pairs that are easy to confuse."
   - One reader per area (the area's expert, or `code-digester`) returns its terms with `path:line`. A few readers at a time is enough.
   - The main thread condenses each report into `docs/agent-knowledge/glossary/<area>.md`, adds the area's row and its Phrasebook lines to `docs/agent-knowledge/glossary.md`, and runs `python3 .claude/skills/asfritecxflow/scripts/check-glossary.py .` until it ends with `problems: 0`.
   - Then a different reader checks each area file against the code, claim by claim. The script only proves that the paths and names exist; a first draft still gets a few behaviours wrong.
   - Skim the Phrasebook yourself and change any phrase you would not say. From then on the glossary grows by itself at each kickoff.
6. **Verify.** `ls .claude/skills/asfritecxflow/references/playbooks .claude/agents .claude/rules docs/agent-knowledge` shows the ten playbooks, ten house agents plus each expert, five rules and the knowledge scaffold with `glossary.md`, `glossary/` and `PROPOSALS.md`. `grep -n '^## Standing invariants' CLAUDE.md` (or `AGENTS.md`) finds the invariants section, unless the project has none yet. `git check-ignore .claude/worktrees/x` prints the path.
7. **Do Path A steps 10 and 11:** the edit stop when the user wants it, the cleanup and the commit.

---

## Optional: SessionStart reminder

A SessionStart hook can echo one line so every session opens with the contract in view (the inbox hook from Path A step 5b already adds its own line while proposals are pending), for example:

```
asfritecxflow: kick off first (plain summary, glossary in docs/agent-knowledge/glossary.md) and change no file before the user's OK, however small the job; main thread owns scope, decisions and the final answer; delegate bounded work to house agents (.claude/agents); code-reviewer after code changes; shared knowledge in docs/agent-knowledge (agents propose, a hook files each proposal in PROPOSALS.md, you dispose of every one)
```

---

## Cleanup (both paths)

When the project uses both runtimes, finish `DEPLOY-CODEX.md` first: this deletes it too.

```
rm -rf asfritecxflow
```

Nothing installed depends on the kit folder.
