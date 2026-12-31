# Playbook: multi-phase delivery

**Role:** you own the plan and the verdicts, never the code. Writers land each phase. You sequence the phases, verify each one, and carry facts forward. A phase is an integration checkpoint, not an approval stop. This file is the single source for the phased protocol.

**Kickoff:** this route waits for the user's OK on the plain summary and saves the kickoff record (`references/kickoff.md`). The record goes in the run folder.

Contents: Entry criteria · Steps · Phase spec · Per-phase cycle · `decisions.tsv` · Testing bar · Done when · Reply shape.

## Entry criteria

Use phases when a code-authoring change meets ANY of these:

- it spans two or more subsystems;
- it touches about four or more files that each carry a design decision;
- it stacks schema, code and UI in one change;
- it would need more than one `code-developer` dispatch to land.

Below that bar, use `references/playbooks/feature.md` or `references/playbooks/bug-fix.md`.

## Steps (copy into todos; mark any you skip `skip: <reason>`)

1. **Open the run's worktree** (`references/worktree-runs.md`) **and the run folder in it**, at `docs/runs/<YYYY-MM-DD-slug>/`. The folder holds:
   - `README.md` with a state table, which is the one home for status;
   - `standing-orders.md` (`references/brief-contract.md` § Standing orders);
   - `kickoff.md`, the kickoff record;
   - `decisions.tsv` (see below);
   - the plan, when one is written.
2. **Present the phase list**, with a name and a one-line scope for each, and proceed.
   - Pause for the user only for a material choice, a destructive action, an external mutation or expanded authority.
   - Commits follow § Per-phase cycle, step 7. Don't push, open a pull request or merge unless the user asked.
   - Give every dispatch absolute paths under the worktree (`.claude/rules/worktree-agent-dispatch.md`).
3. **Write the phase specs** (see below). Check that the sequence is verifiable: each phase can be checked before the next starts.
4. **Review the plan before the first writer.** When the plan adds or changes a table, a storage format or a lock order, or a phase spec carries more than a few design decisions, dispatch `adversarial-reviewer` and the model-diverse second opinion on the plan document itself (`references/review-gate.md` § When to run which), triage, and revise the plan before any brief goes out. Record it as `review-<phase>-plan.md`. The user's approval of the plan is a scope decision, not a design review.
   - A phase that changes when a save may be sent again, or what two saves at once may do (retry keys, retries, row locks), gets this review whatever its size.
   - Work added mid-run, by a pickup or a follow-up message, gets its own spec in the plan before code, and this step's test applies to it. An audit or a review report is input to that spec, not the spec.
5. **Pilot the first phase end to end.** Fix the brief template from what the pilot teaches before running later phases, especially before any parallel fan-out.
6. **Run the per-phase cycle** (see below) for each phase. Add a row to `decisions.tsv` at each decision point, and update the README state table.
7. **Close out:**
   - Run the docs staleness audit and rule capture once, over the whole accumulated change.
   - Clear the knowledge-proposals inbox: every entry applied, rejected or deferred with a reason.
   - Run the reflect pass and update the open list, `docs/agent-knowledge/open-suggestions.md` (`references/rule-capture.md` § Reflect pass).
   - Write the finish report.

## Phase spec

A phase is the smallest unit that carries its own test cycle and is worth an independent review.
- Fold setup into the phase that needs it.
- Split only where a reviewer could reject one phase while approving its neighbor.

Each phase spec contains:

| Part | Contents |
|---|---|
| **Outcome** | The observable result. |
| **Files** | Files to create, modify and test, as exact paths, plus the surfaces explicitly excluded. |
| **Interfaces** | What it consumes from earlier phases and produces for later ones, as exact signatures in a fenced block. That block is the contract (`.claude/rules/writer-brief-crib-digests.md`). |
| **Acceptance criteria** | The testable statements that define done. |
| **Validation** | The targeted tests plus the standard checks, the target evidence level (`references/brief-contract.md`), and a **Pass when:** predicate. |
| **Regression guard** | Needed when the phase's risk is wiring that unit tests of pure helpers can't reach (process lifecycle, signals, teardown order). Name what holds that wiring after the run, and the check that closes the guard. Start from the coarsest guard that does the job: the tool's own live run, then one whole-file digest whose failure message sends the editor to the live steps, then pins on single properties of the source. A guard that a reviewer asks for mid-gate is a plan change: write this row before you brief the fix wave. |
| **Review requirements** | `code-reviewer` always. Add `adversarial-reviewer` and the model-diverse second opinion when the phase carries a material design choice. A plan review before code counts here too. |
| **Browser and end-to-end** | A browser pass when the phase changes rendered UI. A phase that adds client behavior depending on router history, sign-in state or tab visibility gets its browser check in the wave that adds it, not only at the gate. At the phase close, run the end-to-end tests the phase changed and their neighbors; run the full suite once at the run close and before a merge. A project without such tests says so here. |
| **Blocking conditions** | What must hold before the next phase starts. |

No placeholders. That means no "TBD", no "add appropriate error handling" without showing it, and no stub or TODO deliverables. Every spec carries what a fresh agent needs.

## Per-phase cycle

1. Fill the phase brief (`references/dispatching-code-developer.md` § Phase briefs) and dispatch a writer.
   - A fresh writer per phase is the usual default, since a concise current brief beats a long transcript.
   - Pre-warm research for any external library the phase touches: `docs/agent-knowledge/research/`, or else `research-specialist` first.
2. The writer runs red-green per the spec, takes each new refusal, lock and guard out once (§ Testing bar), checks its own work, and returns a diff report.
3. Inspect the phase delta and run the targeted checks yourself. After a change to an index, a query or a migration, that includes the project's whole integration suite, on disposable data (`references/review-gate.md` § How to dispatch).
4. Run the review gate on the phase delta (`references/review-gate.md`).
   - Triage and record the dispositions with Raised-by.
   - Bind the verdict to the phase's tree state.
5. Fix confirmed in-scope findings, recheck, and re-review when a fix changes behavior.
   - When a finding names a structural alternative to what the phase is building, and the cheaper fix would build a bridge that a later phase replaces, ask the user before the first fix wave that builds on the bridge. State in the question what removing the bridge will cost (files, tests, migrations).
6. Dispose of the phase's knowledge proposals: validate each, then apply, reject or defer it (`references/knowledge-proposals.md`). A deferred one carries to closeout. Add a `decisions.tsv` row.
7. **Commit, when the user allows it, then advance.** A phase is closed when its README row says done, its gate is triaged and its checks pass.
   - Leave it uncommitted unless the user asked for commits in this run, or the project's `CLAUDE.md` says that closed phases are committed to the run's own branch. Under that line, commit each closed phase without asking again.
   - Run the project's own check before a commit first, when it has one. Name the phase in the commit subject and record the commit hash in `decisions.tsv`.
   - Never commit on the main branch, and never stage handoff notes or env files.

Parallelize inside a phase only when tasks are independent and write ownership doesn't overlap (`references/principles.md`: separate-before-serializing-shared-state). You integrate the results and carry facts learned in earlier phases into later briefs.

## `decisions.tsv`: the run's resume index

Columns, tab-separated, with this header row:

```
ts	phase	decision	why	evidence	result
```

- Rows are append-only. Log decision points only, not every action.
- Supersede a row by appending a new one that names the old one. Never edit a row.
- Keep each row to one line, with no tabs inside cells.
- `evidence` carries an evidence label and its command, path or tree hash. `result` is `done`, `reverted`, `superseded` or `open`.
- After a compaction or restart, read the README state table and the tail of `decisions.tsv` before anything else, then `git status` and `git diff`. Trust the trail and the tree over recollection.
- A long observational ledger is optional. If you keep one, it holds evidence only; status lives in the README state table, and decisions live in the TSV. Don't copy status by hand into several files.

## Testing bar

Red-green in every phase:
1. Write the failing test.
2. Run it and confirm it fails for the expected reason.
3. Implement the minimal code.
4. Run it and confirm it passes.

Every numbered acceptance item gets a failing test of its own. The phase's review record holds the table: item, test, and what the test did on the old code. An item with no row has not been shown to work.

Before the review gate, the phase's writer takes each new refusal, lock and guard condition out once, one at a time, puts it back with Edit before the next, and adds a row naming the test that goes red. When none does, add one. When only an integration or browser test does, add a unit test or say why not. Keep one dispatch to about four of these and split a longer list. The writer restores each one by the unique text around it, runs one final green test, and ends its report with the line `NO MUTATION REMAINS IN THE TREE`. A report that breaks off mid-list means that one may still be in the tree: check the tree yourself before anything else.

A test that pins source text asserts an exact allowed list or an empty set, not a list of forbidden spellings: there is always one more spelling.

A phase with genuinely no testable surface, such as pure CSS, says so in its spec and falls back to typecheck, lint and manual or browser verification. Record the fallback; never skip the test step silently.

## Done when

- Every phase is verified and reviewed, with bound verdicts.
- The README state table is current.
- Every knowledge proposal is applied, rejected or deferred with a reason.
- The new suggestions are on the open list and named to the user.

## Reply shape

- **Outcome.**
- **Phase table:** phase, files, checks with verification level, and review dispositions.
- **Deferred findings.**
- **New suggestions** of this run only, in everyday words, and how many older ones wait on the open list.
- **Knowledge proposals**, each with its disposition, or `none received`.
- **New glossary entries**, in one plain line, or `none`.
- **Not verified.**
- **Agent accounting.**
