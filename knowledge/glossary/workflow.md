# Glossary: asfritecxflow

Part of the [project glossary](../glossary.md), which owns the entry shapes and the Phrasebook.

## Project names

- **asfritecxflow** — The working method this project uses with its AI assistant: one main thread plans and decides, and helper agents do bounded pieces. Where: `.claude/skills/asfritecxflow/SKILL.md`. (2026-12-21)
- **main thread** — The conversation the user talks to. It owns the scope, the decisions and the final answer. Where: `.claude/skills/asfritecxflow/SKILL.md`. (2026-12-21)
- **house agent** — A helper with one narrow job, such as reading, writing or reviewing. Where: `.claude/rules/agents-roster.md`. (2026-12-21)
- **domain expert** — A read-only house agent that knows one area of the project. Where: `.claude/skills/asfritecxflow/references/domain-expert-template.md`. (2026-12-21)
- **kickoff** — The first step of every new task: turn the request into exact terms, question it, confirm it in plain words, and record new terms. Where: `.claude/skills/asfritecxflow/references/kickoff.md`. (2027-01-02)
- **kickoff record** — The engineering version of a request. It is saved as `kickoff.md` on a long job, and when a helper writes the change. Where: `.claude/skills/asfritecxflow/references/kickoff.md`. (2027-01-02)
- **small job** — One or two files and no design decision. The main thread makes the change itself, with at most one reviewer. Where: `.claude/skills/asfritecxflow/SKILL.md`. (2027-01-02)
- **playbook** — The step list for one kind of task, such as a feature, a bug fix or a review. Where: `.claude/skills/asfritecxflow/references/playbooks/feature.md`. (2026-12-21)
- **brief** — The written instructions one agent receives, in nine fixed fields. Where: `.claude/skills/asfritecxflow/references/brief-contract.md`. (2026-12-21)
- **review gate** — The independent check that follows every code change. Where: `.claude/skills/asfritecxflow/references/review-gate.md`. (2026-12-21)
- **run folder** — The folder holding one run's status, decisions, standing orders and, where there is one, the kickoff record. Where: described in `.claude/skills/asfritecxflow/references/playbooks/multi-phase.md`. (2026-12-21)
- **standing orders** — The user's instructions in force for a run, each one quoted and dated. Where: `.claude/skills/asfritecxflow/references/brief-contract.md`. (2026-12-21)
- **knowledge proposal** — A note update an agent suggests. It goes to an inbox, and the main thread applies, rejects or defers it. Where: `docs/agent-knowledge/PROPOSALS.md`, `.claude/skills/asfritecxflow/references/knowledge-proposals.md`. (2026-12-21)
- **reflect pass** — The look back at the end of a multi-phase run: what cost time, and which rules would prevent it. You approve each suggestion. Where: `.claude/skills/asfritecxflow/references/rule-capture.md`. (2026-12-30)
- **open list** — The one list of suggestions from all look-backs that you haven't answered, with the known small faults. A row passed over twice is closed. Where: `docs/agent-knowledge/open-suggestions.md`. (2026-12-30)
- **release guardian** — The agent that checks everything before it becomes public, and then publishes it after your yes. Where: `.claude/agents/release-guardian.md`. (2027-01-01)
- **release profile** — The note on what this project publishes, where, and what may be let through. Where: `docs/agent-knowledge/release-profile.md`. (2027-01-01)
- **leak check** — The guardian's look inside what goes out, for private details, private words and keys. Where: "How to look" in `.claude/skills/asfritecxflow/references/release-types.md`. (2027-01-02)
- **check script** — A small program, fewer than 300 lines, that the guardian writes for one project, so that the next check is shorter. Where: "Your scripts" in `.claude/skills/asfritecxflow/references/release-types.md`. (2027-01-02)
- **READY** — The guardian's answer that exact files and commands were checked and nothing was found. Your yes counts for what it lists, and for nothing else. It holds for a day. Where: "Output" in `.claude/agents/release-guardian.md`. (2027-01-02)
- **private words** — Your own list of words that must never go out, in a file outside every project. Where: described in `docs/agent-knowledge/release-profile.md`. (2027-01-01)
- **main checkout** — The project folder you open and build from. It stays on the main branch, without unfinished work. Where: `.claude/rules/worktree-agent-dispatch.md`. (2026-12-30)

## Engineering terms

- **subagent** — A separate AI helper the main thread starts for one task. It sees only its brief and reports back once. Here: `.claude/rules/agents-roster.md`. (2026-12-21)
- **skill** — A packaged set of instructions the assistant loads for a particular kind of task. Here: `.claude/skills/asfritecxflow/SKILL.md`. (2026-12-21)
- **glossary** — A list of terms with their meanings. Here: this folder and its index, `docs/agent-knowledge/glossary.md`. (2026-12-21)
- **acceptance criteria** — The observable results that must be true for a piece of work to count as done. Here: a section of every kickoff record, `.claude/skills/asfritecxflow/references/kickoff.md`. (2026-12-21)
- **scope** — What a piece of work includes, and what it leaves out. Here: a field of every brief, `.claude/skills/asfritecxflow/references/brief-contract.md`. (2026-12-21)
- **invariant** — A rule that must hold after every change, whatever else happens. Here: the kickoff record lists the ones a job touches, `.claude/skills/asfritecxflow/references/kickoff.md`. (2026-12-21)
- **worktree** — A second working folder of the same project, on a branch of its own. Here: every change is made in one, `.claude/skills/asfritecxflow/references/worktree-runs.md`. (2026-12-30)

## Easily confused

- **kickoff record** vs **brief** — The record is the request in exact terms, written once per run. A brief is the instruction sheet for one agent, and draws on the record. (2026-12-21)
- **reader** vs **writer** — A reader agent only looks and reports. A writer agent changes files, and only the ones its brief names. (2026-12-21)
- **review gate** vs **leak check** — The review gate looks for mistakes in a change. The leak check looks for private things in the finished files. (2027-01-01)
- **main checkout** vs **worktree** — The main checkout is your own folder and stays clean. A worktree is the run's folder, removed after its work is merged. (2026-12-30)
- **knowledge proposal** vs **suggestion** — A proposal corrects or adds a note, and the main thread decides. A suggestion changes how the work is done, and you decide. (2026-12-30)
