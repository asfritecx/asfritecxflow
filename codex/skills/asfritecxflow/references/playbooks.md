# Playbooks

Classify the task, pick one playbook, and copy its steps into the plan. Mark any step you skip as `skip: <reason>`, so skips stay visible. Route again when the user starts a new task.

The Claude twin keeps one file per playbook, under `.claude/skills/asfritecxflow/references/playbooks/`.

Contents: Investigation · Bug fix · Feature · Refactor · Review · Multi-phase · Autonomous run · Session pickup and pause · Docs, skills, rules and agents · Release and publish.

**Every playbook starts with the kickoff** (`kickoff.md`), which also picks the route. A job that changes any file waits for the user's OK on the plain summary, however small it is, and changes nothing before that: feature, bug fix, refactor, docs and skills, multi-phase and autonomous run. An autonomous run asks every question first, because nothing can be asked once it is unattended. After the OK, a multi-phase or autonomous run saves the kickoff record as `kickoff.md` in its run folder; another job saves it in `docs/runs/<YYYY-MM-DD-slug>/` when a helper writes the change or the work may outlast the conversation. Investigation and review give the plain summary and start, waiting only on a doubt or when the request reads two ways. When the user asks how or whether something can be done, answer first, with what would change, what would stay out and which helpers would run; their OK to that is the kickoff's OK. A release gives the plain summary and starts the check, which publishes nothing and writes only the release profile and the guardian's own check scripts. It can build or pack the files first, and a project's first release takes longer, because the guardian reads the project first (say so when either holds); publishing waits for the user's yes to the finished check. A pickup runs no kickoff and re-reads the run's `kickoff.md`, unless the job never got the user's OK; when the trail doesn't say, ask.

**Every playbook that writes opens the run's worktree before the first write** (`docs/agent-rules/worktree-agent-dispatch.md`).

**Every playbook ends with the knowledge-proposals step.** Copy it into the plan as the last step before the reply: file the agents' proposals in `docs/agent-knowledge/PROPOSALS.md`, validate each, then apply, reject or defer it, and list every disposition in the reply (`knowledge-proposals.md`). In multi-phase runs, do it at each phase close and again at closeout. At a pickup, read the inbox first; at a pause, leave the remainder deferred with a reason.

## Investigation

**You own the explanation. Nothing is edited.**

1. Restate the question as sub-questions that evidence can answer.
2. Use one reader for a simple question, or read it yourself; always yourself when it is about a change that would be a small job. For a complex one, spawn 2–4 parallel explorers: `code-digester`, the matching `<prj>-<domain>-expert`, or `deep-analyst`.
3. All explorers return the same sections: Components, Flow, Files read, Boundaries, Non-obvious, Open questions, NOT COVERED.
4. Send external facts to `research-specialist`.
5. Settle any disagreement between explorers in the code yourself, and check every load-bearing claim yourself before you reply.

**Reply:** Overview, Key concepts, How it works, Where things live, Gotchas, all with evidence labels.

## Bug fix

**You own the diagnosis and the proof.**

1. Reproduce the bug and record the failing command verbatim.
2. Narrow the hypotheses by bisection.
3. Confirm the mechanism with runtime evidence.
4. Land a failing test first (for behavior that depends on real backing services, use your integration-test harness, `<your integration tests>`).
5. Fix the root cause.
6. Grep for the same pattern elsewhere.
7. Paste the output before and after the fix.
8. Run the review gate, then keep guidance current.

**Stop:** after two failed fixes that share one premise, attack that premise before trying again.

## Feature

**You own the design and the integration.**

1. Scope the work: check the branch, the skills and the digests.
2. Name the data shape first, as an interface block.
3. Run the throughput checkpoint: blocking first steps, independent workstreams, shared mutable state, and the smallest safe decomposition. Mark any that don't apply `n/a: <reason>`.
4. Settle factual questions with a throwaway prototype instead of asking the user.
5. Sketch two designs only when the design is contested. Screen both for shallow modules, information leakage and pass-through methods.
6. Switch to Multi-phase if the work meets its entry criteria.
7. Build through the brief contract.
8. Verify on the matching surface, then run the review gate.

## Refactor

**You own behavior preservation.**

1. Name what gets simpler, and measure it.
2. Pin the current behavior with characterization tests.
3. Subtract before adding.
4. Map every caller.
5. Migrate every caller and delete the old API in the same wave.
6. Characterization tests must pass unchanged.
7. If the code isn't easier to read, revert your own edits by hand.

## Review

**You own the verdict, not the fixes.**

1. State the intent and the review scope.
2. Bind the tree state.
3. Run the reviewers independently, in one wave.
4. Verify every finding yourself.
5. Triage the findings with an agreement map (`review-gate.md`).
6. Deliver the verdict. Fix things only if asked. When there is something to act on, end with what would change, what would stay out and which helpers would run; the user's yes to that is the kickoff's OK.

## Multi-phase

**You own the plan and the verdicts, never the code.**

**Entry criteria.** Use this playbook when any of these holds:
- the work spans two or more subsystems;
- about four or more files each carry a design decision;
- schema, code and UI are stacked in one change;
- landing it needs more than one writer dispatch.

**Steps:**
1. Open the run's worktree and, in it, `docs/runs/<YYYY-MM-DD-slug>/` with:
   - `README.md`, whose state table is the one home for status;
   - `standing-orders.md`;
   - `kickoff.md`, the kickoff record;
   - `decisions.tsv`.
2. Write each phase with these parts:
   - an outcome;
   - files owned and files excluded;
   - interfaces as a fenced block, which is the contract;
   - acceptance criteria;
   - validation, with an evidence level and a **Pass when** predicate;
   - a regression guard, when the phase's risk is wiring that unit tests of pure helpers can't reach (process lifecycle, signals, teardown order): what holds that wiring after the run, and the check that closes the guard. Start from the coarsest guard that does the job. A guard that a reviewer asks for mid-gate is a plan change: write this part before you brief the fix wave;
   - review requirements (a plan review before code counts here too);
   - browser and end-to-end: a browser pass when the phase changes rendered UI, given in the wave that adds client behavior depending on router history, sign-in state or tab visibility, not only at the gate; at the phase close the end-to-end tests the phase changed and their neighbors; the full suite once at the run close and before a merge. A project without such tests says so here;
   - blocking conditions.

   No placeholders.
3. Review the plan before the first writer. When the plan adds or changes a table, a storage format or a lock order, or a phase carries more than a few design decisions, dispatch `adversarial-reviewer` on the plan document itself (`review-gate.md`), triage, and revise the plan before any brief goes out. Record it as `review-<phase>-plan.md`. The user's approval of the plan is a scope decision, not a design review.
   - A phase that changes when a save may be sent again, or what two saves at once may do (retry keys, retries, row locks), gets this review whatever its size.
   - Work added mid-run, by a pickup or a follow-up message, gets its own spec in the plan before code, and this step's test applies to it. An audit or a review report is input to that spec, not the spec.
4. Pilot the first phase end to end.
5. For each phase:
   1. dispatch a fresh writer with a phase brief;
   2. the writer works red-green, with one failing test for each numbered acceptance item; the phase's review record holds the table of item, test and result on the old code. Before the gate, each new refusal, lock and guard condition is taken out once, one at a time and put back by an edit, and the table names the test that goes red; when none does, add one; when only an integration or browser test does, add a unit test or say why not. Keep one dispatch to about four of these and split a longer list. The writer restores each one by the unique text around it, runs one final green test, and ends its report with the line `NO MUTATION REMAINS IN THE TREE`. A report that breaks off mid-list means that one may still be in the tree: check the tree yourself before anything else. A test that pins source text asserts an exact allowed list or an empty set, not a list of forbidden spellings: there is always one more spelling.
   3. inspect the delta and run the checks yourself, with the project's whole integration suite, on disposable data, after a change to an index, a query or a migration (`review-gate.md`);
   4. run the review gate, binding the verdict to the tree state;
   5. fix and recheck. When a finding names a structural alternative to what the phase is building, and the cheaper fix would build a bridge that a later phase replaces, ask the user before the first fix wave that builds on the bridge, stating what removing it will cost (files, tests, migrations);
   6. commit the closed phase when the user allows it (Commits and pauses, below), then advance.

   Parallelize only across disjoint write sets.
6. Close out with:
   - one staleness audit and rule capture over the whole change;
   - the reflect pass, with its rows on the open list, `docs/agent-knowledge/open-suggestions.md` (`rule-capture.md`);
   - the finish report, which names only this run's new suggestions and how many older ones wait.

**Commits and pauses.** A phase is an integration checkpoint, not an approval stop. It is closed when its README row says done, its gate is triaged and its checks pass. Leave it uncommitted unless the user asked for commits in this run, or the project's `AGENTS.md` says that closed phases are committed to the run's own branch. Under that line, commit each closed phase without asking again: run the project's own check before a commit first, name the phase in the subject, and record the hash in `decisions.tsv`. Never commit on the main branch, and never stage handoff notes or env files. Don't push, open a pull request or merge unless the user asked. Pause only for a material choice, a destructive action, an external mutation or expanded authority. Don't assume a fixed context window. Spawn a fresh task when a concise brief is safer than a long thread.

**`decisions.tsv`.** The header is `ts	phase	decision	why	evidence	result`, tab-separated.
- Rows are append-only and record decision points only.
- To supersede a row, append a new one. Never edit an old row.
- Keep each row to one line, with no tabs inside cells.
- `evidence` carries a label and a command, path or tree hash.
- `result` is `done`, `reverted`, `superseded` or `open`.
- On resume, read the README state table and the TSV tail first, then `git status` and `git diff`.

## Autonomous run

**You own the finish condition.**

1. Write the exit predicate as a command. A duration is only a budget.
2. Work in the run's worktree.
3. Open the run folder in it, with `kickoff.md`, `standing-orders.md` and `decisions.tsv`, and keep the trail there.
4. Each iteration makes one change, runs one check and adds one trail row.
5. Never relax the predicate by weakening tests, disabling lint rules or skipping checks.
6. A plateau is not a stop: change the approach.
7. Stop at the predicate, or at a genuine dead end, with a write-up.

## Session pickup and pause

**You own continuity.**

**To pick up:**
1. Find the run folder. An unfinished run's folder is in its worktree: start with `git worktree list`. Read the proposals inbox of that worktree and of the main checkout.
2. Check whether an agent named in the pause note is still running, or has already reported, before you re-dispatch its work. Save a late report to the run folder before you triage it.
3. Read the README state table, `kickoff.md` when the run has one, `standing-orders.md` and the `decisions.tsv` tail.
4. Compare them with `git status` and `git diff`.
5. Re-verify inherited claims before building on them.
6. When the pickup message also adds work, write its spec before code (Multi-phase step 3).
7. State the next move.

**To pause:**
1. Stop at a safe boundary. List each agent still in flight by name, with what its report is for.
2. Add a trail row.
3. Write a recall capsule into the README:
   - at most five bullets;
   - threads tagged `[verified, uncommitted]`, `[in flight <branch>]`, `[waiting for the user's OK]`, `[planned]` or `[merged #N]`;
   - problems;
   - the next move.

## Docs, skills, rules and agents

**You own reader load.**

1. Change each fact in the file that owns it, and point to it from elsewhere.
2. Subtract first, and prefer a mechanism to prose.
3. Anchor edits by verbatim text.
4. Check frontmatter and links.
5. Write the twin for any shared fact (`.claude/` ⇄ `.agents/skills/`, `docs/agent-rules/`, `.codex/agents/`). Never mirror model or effort tiers.
6. Audit with `skill-auditor`, the matching `<prj>-<domain>-expert` for a single-domain skill, or `asfritecxflow-sync` for the workflow layer.
7. If a skill misbehaves mid-task, fix it later as its own change.

## Release and publish

**You carry messages between the user and `release-guardian`.** You don't judge whether something is fit to go out, and you don't send it. Use this for everything that becomes public, small or large. A push inside a private repository isn't one, unless it starts something public (the release profile names those).

1. Finish the work first: the review gate is closed, the notes are written, and everything that should go out is committed. What is still missing, the version or the notes too, is a job of its own that waits for the user's OK.
2. Spawn `release-guardian` with what goes out, where, and the commands the project uses. Leave out what you think of it. Use `fork_turns: "none"` and no model or effort override, so that it runs at its own tier.
3. Act on its answer.
   - `NEEDS_CONTEXT`: get what it asks for: from the user what only they know, from `research-specialist` a missing fact about a registry or a host. Then use `collaboration.followup_task` with the same agent.
   - `STOP`: tell the user what was found and where, never the value. Fix it as work of its own, and have the new files checked. When only the instructions are at fault, say so, and have the guardian look again. When the guardian proposes to let something pass, ask the user. After a yes, pass their words on: the guardian writes the line, and checks again.
   - `READY`: read what was checked and what it couldn't check. When something that goes out isn't on its list, send it back.
   - With each answer, look at `git status` and at what changed in the profile. A line that lets something pass, under whatever heading, needs the user's yes, and `passed.txt` changes only with `PUBLISHED`. Then read each one under SCRIPTS yourself and run its `--test`; before that it doesn't count.
     - It has fewer than 300 lines, only looks (nothing sent, fetched or deleted outside its work folder), holds no private value, and finds no less than before.
     - Its test runs the whole script, the gathering of the lists too, and has a sample for each line of "What the search has to find" ([release types](release-types.md)) that it is meant to cover.
     - Compare with your own list, `~/.config/release-guardian/checked/FOLDER.sha256` (FOLDER: the name of the project's main folder). It lies outside the project, so that a pull or a merge can't change it along with a script: in `docs/agent-knowledge/`, run `shasum -a 256 -c` on it. A new file doesn't show there, so look at `ls -A release-scripts` too. Read every file that differs or isn't on it, also one that the guardian didn't name. Write it anew, with `shasum -a 256 release-profile.md release-scripts/*`, only when each file is right and the user has said yes to each line that lets something pass. Without scripts, take the profile alone.
     - One that isn't right goes back, and what it covered is checked again. Scripts need no review gate and no worktree.
4. Ask the user. Say in one line which scripts are new or changed and that you read them, and after a first release what the profile says. Name everything that the profile lets through. Say what becomes public, with its version or commit, where, who can see it, what couldn't be checked and what can't be taken back. Wait for a clear yes; one from before the check, or to something else, isn't one. In an unattended run nothing is published: leave the READY and say so.
5. Pass the user's own words to the same agent. It compares once more that nothing has changed, and publishes. If it is gone, a fresh one checks from the start, and the user is asked again.
6. Download what is public now, as a stranger would, and compare its SHA-256 (`shasum -a 256`) with the guardian's. A file that the host changed or added gets looked at, in the way of [release types](release-types.md) § How to look. For a push, compare the commit, and look at the page without being signed in.
7. Save the profile and the guardian's scripts, and dispose of its knowledge proposals ([knowledge proposals](knowledge-proposals.md)). Look at the changes as in step 3, a script that was mended after the publishing too. Ask the user before the commit. In a public repository it goes along with the next push and isn't worth one of its own.

**A release that waits as a draft** goes round twice: once to make the draft, and once to publish it, each with its own check and the user's yes. When a workflow on the host builds the files, have it end in a draft; those files are downloaded and checked for the second round.

**Without a READY,** ask the user each time: name the command, the place and what wasn't checked. After a yes, the user runs it themselves; you don't. Never offer that way out yourself. **If something has leaked already,** say so at once: change a key first, then take the files down after the user's yes, through the guardian, and say which copies stay ([release types](release-types.md), "Taking back").

**Reply:** what is public now, what was checked before and after, what couldn't be checked or taken back, what was let through and why, and the new and changed scripts with what each one covers.
