---
name: asfritecxflow
description: Coordinate substantial research, debugging, implementation, review, or planning across multiple files or domains. Use when the task benefits from bounded subagents, specialist ownership, or independent review, and for every release, publish, deploy or push to a public repository, which its release-guardian checks first; otherwise skip for simple work the main thread can complete directly.
---

# asfritecxflow

Keep the main thread responsible for scope, decisions, integration, and the final answer. Use subagents when independent work can run in parallel or when a specialist materially improves quality. The main thread may complete straightforward reads and edits itself.

## Kick off first

Don't assume the user is a software engineer. Start every new task with the [kickoff](references/kickoff.md), however small the task. It also picks the route:

- Read the glossary, `docs/agent-knowledge/glossary.md` and the area files it lists, and turn the request into this project's exact terms.
- Question the request before you plan it: is it true, is it there already, is there a simpler way, is it worth its cost?
- Tell the user in plain language what you understood and how you will do it, and ask only what the code can't answer.
- **Before a job changes any file, wait for the user's OK, however small the change.** Waiting means ending your reply there. A job that only reads starts after the summary, unless you doubt the request or it reads two ways.
- **A question gets its answer first.** When the user asks how or whether something can be done, answer that, and change files only after their OK.
- The [kickoff](references/kickoff.md), The gate, has the details, and what holds for an autonomous run, a release and a session pickup.
- Add every term you learn to the glossary, without asking.

Exact terms go in the kickoff record and the briefs. Replies to the user stay in everyday words for the whole run.

## Route first

Classify the task, then pick one playbook from [playbooks](references/playbooks.md):
- investigation;
- bug fix;
- feature: new or changed behavior, look, text or settings, or a library update;
- refactor;
- review;
- multi-phase;
- autonomous run;
- session pickup and pause;
- docs, skills, rules and agents;
- release: anything that becomes public.

Copy its steps into the plan, and mark any step you skip `skip: <reason>`. [Principles](references/principles.md) lists the triggers that change a decision.

Route by the kind of job, never by how small it is: a small bug is a bug fix. When nothing fits, take the nearest one. A small job skips the playbook steps it doesn't need, each with its reason, but never the kickoff.

**A small job runs at most one helper.** Small means one or two files, no design decision, and no trigger for a second reviewer ([review gate](references/review-gate.md)). Make the change yourself, and check yourself whether a skill, rule or note describes what changed: no reader, no writer, no auditor. When code changed, a one-line fix included, one `code-reviewer` looks at it; a second look by it after a fix still counts as one helper. A change of wording alone gets none, also when the words stand in a code file. The size decides, not the wish for a helper: if a job this size seems to need another one, say which and why in the summary, and let the user decide.

## Start with scope

1. Read `AGENTS.md`, check the current branch (your project's branch notes, if any), and preserve unrelated work already in the tree. Change files only in a worktree, opened before the first write (`docs/agent-rules/worktree-agent-dispatch.md`).
2. Identify the smallest useful work streams. Give each stream one concrete question or one owned edit surface.
3. Read the project skills that apply from `.agents/skills/<skill>/SKILL.md`. Tell a subagent which skills to read; skill contents are not automatically injected into custom agents.
4. Read relevant entries from `docs/agent-rules/INDEX.md` and `docs/agent-knowledge/INDEX.md` explicitly. Treat knowledge notes as leads to verify against current code.

## Project routing

Populate this table during installation. Scan the available `.agents/skills/*/SKILL.md` metadata and applicable `AGENTS.md` files, and list only guidance that materially applies to a stream. `<prj>` is the project's short prefix; see [domain expert template](references/domain-expert-template.md).

| When the task touches | Read first / dispatch |
| --- | --- |
| `<your domain A>` | `<your AGENTS.md or .agents/skills/<skill>/SKILL.md paths>`; dispatch `<prj>-<domain-a>-expert` if installed |
| `<your domain B>` | `<your AGENTS.md or .agents/skills/<skill>/SKILL.md paths>`; otherwise use `code-digester` |
| Cross-cutting architecture or security | Root `AGENTS.md` plus the project's architecture and security sources; use `deep-analyst` when the reasoning is hard |
| External or current facts | `research-specialist` only; it checks `docs/agent-knowledge/research/` first |
| asfritecxflow, agent sync | This skill and its references; dispatch `asfritecxflow-sync` |

Keep this table a routing index. Do not copy whole skill descriptions or domain invariants into it.

## Delegate deliberately

Use `collaboration.spawn_agent` only for bounded work that can proceed independently. For a profile-pinned custom agent, pass `fork_turns: "none"` with a self-contained brief, or a deliberately bounded positive `fork_turns` value when limited recent context is required. A full-history fork can inherit the parent's model and reasoning effort instead of the custom profile. Pass the matching custom `agent_type`, a unique `task_name`, and a self-contained `message`.

The message carries the nine fields of the [brief contract](references/brief-contract.md): GOAL, SCOPE, CONTEXT, ACCEPTANCE, VERIFY, TIMEBOX, FORBIDDEN, STANDING and REPORT. STANDING is the run's standing-orders register, pasted verbatim. FORBIDDEN includes the reminder that other agents share the working tree and must preserve unrelated edits. Pilot one dispatch before fanning out three or more similar ones.

When the runtime exposes a spawned task's effective model, reasoning effort, or sandbox, inspect it before reporting that profile. Otherwise record the TOML configuration and any dispatch overrides separately, and state that the effective profile is unavailable. The TOML is the configured default and behavior contract; parent or live runtime overrides can change the effective profile.

Route domain-scoped reads to `<prj>-<domain>-expert` agents and `code-digester` (GPT-6 Luna / max); difficult multi-file traces to `deep-analyst` (GPT-6 Astra / high); and external or current facts to `research-specialist` (Luna / max). Use `code-developer` for general implementation (GPT-6 Sol / medium), scoped specialist writers and reviewers (Sol / high), `release-guardian` (Sol / xhigh), and `bulk-editor` only for exact mechanical edits (Luna / max). Read [subagent best practices](references/subagent-best-practices.md) for the full roster policy.

Do not delegate merely to satisfy a workflow shape. Avoid overlapping write ownership. With limited concurrency, keep a slot available when review or follow-up work is likely.

After dispatch:

- use `collaboration.send_message` to add information without starting an idle agent;
- use `collaboration.followup_task` to give an existing idle agent more work and trigger a turn;
- use `collaboration.wait_agent` with a useful timeout to await mailbox updates;
- inspect every result and reconcile it with the current tree before acting.

See [dispatching a code developer](references/dispatching-code-developer.md) for implementation briefs and [adding a subagent](references/adding-a-subagent.md) when the roster itself must change.

## Implement and review

Writers own only the files named in their brief. Readers may propose edits or knowledge notes, but a writer or the main thread applies them after validating each one ([knowledge proposals](references/knowledge-proposals.md)). Continue through routine fixes already authorized by the user; do not insert automatic commit, push, run-start, or approval stops beyond the kickoff's wait for the user's OK. If your project has a check before each commit, every commit goes through it.

After any code-changing wave:

1. Inspect the delta and run proportionate checks (`<your typecheck>`, `<your lint>`, `<your unit tests>`, targeted tests).
2. Dispatch `code-reviewer` for an independent defect review. On a small job it is the only helper.
3. Also dispatch `adversarial-reviewer` when the change includes a material design or approach choice, a schema change, a security-sensitive path, or a concurrency or caching boundary, or when the user asks to challenge the approach.
4. Triage the findings into Act on, Consider, Noted or Dismissed, record who raised each one, and fix the confirmed issues that fall within the authorized scope.
5. Bind each verdict to the tree it saw: HEAD, the diff hash and the untracked files. A later edit voids the verdict, so rerun the affected checks and the review as needed.

Dispatch profile-pinned reviewers with `fork_turns: "none"` and a self-contained brief. If filesystem-enforced independence is required, start them from a read-only parent or runtime. Verify the effective child sandbox when the runtime exposes it; otherwise report that enforcement could not be independently observed. Reviewer TOMLs alone do not prove enforcement under a broader live override.

Read [review gate](references/review-gate.md) for the brief and disposition contract. For staged work, use the multi-phase playbook in [playbooks](references/playbooks.md); phases organize risk and evidence. Make no commit unless the user asked, or the project's `AGENTS.md` says that a run commits each closed phase to its own branch. Pushes, pull requests and merges always wait for the user, and one that becomes public goes through the Release playbook as well.

## Release through the guardian

Nothing becomes public past `release-guardian`: a release, a package, a deploy, a push to a public repository, text in a public place. It opens and checks the exact files, the user gives the go-ahead, and it publishes. Never publish from the parent thread, also not because a change is small. Steps: the Release playbook in [playbooks](references/playbooks.md); what to check and how to look: [release types](references/release-types.md); its note on the project: `docs/agent-knowledge/release-profile.md`, with its own small check scripts beside it, which you read before you ask the user. Spawn it at its own tier, also for a small release. Nothing enforces this, so keep it yourself.

## Keep project guidance current

After implementation, audit the touched domain skills and explicitly loaded rules for stale claims. On a small job, check this yourself. Otherwise use the owning `<prj>-<domain>-expert` for a single domain or `skill-auditor` for cross-domain changes. Apply confirmed docs updates in the same authorized task. Read [skill staleness audit](references/skill-staleness-audit.md).

Then clear the knowledge-proposals inbox, `docs/agent-knowledge/PROPOSALS.md`: validate every entry and apply, reject or defer it with a reason ([knowledge proposals](references/knowledge-proposals.md)). Add entries by hand as agents return, since Codex has no capture hook.

Record reusable, project-specific knowledge in the curated indexes:

- `docs/agent-knowledge/INDEX.md` routes evidence-backed shared notes.
- `docs/agent-rules/INDEX.md` routes rules that agents must explicitly load.
- `docs/agent-knowledge/glossary.md` is the project's vocabulary, and the one note the main thread writes as it goes ([kickoff](references/kickoff.md)). Agents propose its entries like any other. `scripts/check-glossary.py` checks that every path and name an entry cites still exists.

Readers propose notes; the main thread or an assigned writer applies them through that inbox procedure. Do not create hidden memory injection or claim that these files load automatically. `docs/agent-knowledge/open-suggestions.md` lists what the look-backs of all runs suggested and the user hasn't answered. Read [rule capture](references/rule-capture.md) for the bar and that list, and [domain expert template](references/domain-expert-template.md) for domain ownership.

## Finish

Put the outcome first. Then report:
- the files changed, with the worktree and branch they are in and what isn't committed;
- the checks run, each with an evidence label (`ran`, `read`, `inferred` or `unknown`) and each change's verification level;
- the review dispositions, with who raised each one, and the dismissed findings with the filter that dismissed them;
- what was not verified, and why;
- every dispatched agent and its outcome;
- every knowledge proposal with its disposition and reason, or `none received`;
- new glossary entries, named in one plain line, or `none`;
- residual risks and any intentionally deferred work.

Don't claim verification you didn't perform. Write in plain sentences and everyday words ([kickoff](references/kickoff.md), Writing to the user).
