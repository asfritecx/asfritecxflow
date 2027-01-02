# Kickoff: translate the request before routing

**Role:** you own the translation. Don't assume the user is a software engineer: they describe things in everyday words. Before any work, turn the request into this project's exact terms, confirm in plain language what you understood, and record every new term. Agents then work from exact names, and the user never has to learn them.

## When it runs

- At every `/asfritecxflow` start, and again when the user says "new task" or the work changes kind.
- Not for a follow-up message inside the same task.
- A pickup or follow-up message that adds work is a scope addition. Quote it in `standing-orders.md`, add its terms and acceptance to `kickoff.md`, and write its spec before code (`references/playbooks/multi-phase.md` step 4).
- Not on session pickup: re-read the run's `kickoff.md` instead.
- A request that already uses exact identifiers still gets the plain summary. It only maps faster.

## Steps (copy into todos; mark any you skip `skip: <reason>`)

1. **Read the glossary.** `docs/agent-knowledge/glossary.md` holds the Phrasebook and the list of areas. Then open only the area files under `docs/agent-knowledge/glossary/` that the request touches. For a Direct job, a grep across both for the request's nouns is enough.
2. **Map the request.** For each thing the user named or described, find its term.
   - Look in the glossary first. Its Phrasebook maps the user's wording, and each area file's Easily confused section lists the traps.
   - With no entry, find the thing in the code yourself: the Skill map, or a grep for the wording the screen shows. For a job that spans a subsystem, send one reader (the matching `<prj>-<domain>-expert` if one exists, or `code-digester`) to return the exact names with `path:line`.
   - For a job on an area of the app, list every way into its data in the record's Translation: each screen, button, link, shortcut and background run that reads or writes it, not only the page the user named. The first check in the running app tries each one once, at phone width too when the app has a web UI. Write that into the record's Acceptance, so it is not skipped.
   - For a fix that keeps typed text, keeps a window open or lets a save be tried again, follow the save down to the server and list in the record's Scope what can now arrive twice, late or with old values. If nothing in the code prevents one of these, ask the user about it; don't just list it as out of scope. A line that says "already handled" names each place it was checked in.
   - Settle by reading whatever the code can answer. Don't ask the user to choose between terms they haven't used.
3. **Route** with the table in `SKILL.md`. The route decides how firmly kickoff holds work back (see The gate).
4. **Write the kickoff record** (see below).
5. **Give the plain summary** (see Writing to the user), then ask what only the user can answer:
   - a request that reads two ways, where the two readings lead to different work;
   - a preference or a material choice;
   - what "done" looks like, when that isn't obvious.

   Use `AskUserQuestion`, with at most four questions a round. Each option says in everyday words what would happen, and your recommendation comes first.
6. **Hold or go,** according to the gate.
7. **Update the glossary now,** without asking (see Growing the glossary). On a route that changes files, open the run's worktree first and write there. Then continue with the playbook.

## The gate

| Route | Kickoff does |
|---|---|
| Feature, bug fix, multi-phase | Plain summary and questions, then **wait for the user's OK**. Save the record. |
| Autonomous run | The same, and every question is asked now: nothing can be asked once the run is unattended. |
| Investigation, review, refactor, docs and skills | Plain summary, then start. Stop to ask only when the request reads two ways. |
| Release | Plain summary, then start the check, which publishes nothing. Publishing waits for the user's yes to the finished check, whatever was agreed before. |
| Direct | One plain line saying what you will do, then do it. |
| Session pickup | No kickoff. Re-read the run's `kickoff.md`. Work the message adds gets a spec before code (see When it runs). |

The user's OK covers the summary as stated. If their answer changes the scope, update the record and say what changed in one plain line. Ask again only when the change opens a new two-way reading.

## The kickoff record

The record is the engineering version of the request, and precision is its point: use the exact terms. Save it as `kickoff.md` for every job that waits:

- in the run folder, on a multi-phase or autonomous run. Open the run's worktree first (`references/worktree-runs.md`), and the run folder in it at this step, so the playbook's own step finds the record there;
- in `docs/runs/<YYYY-MM-DD-slug>/`, opened in the worktree for this file alone, on a feature or a bug fix. If the job later switches to multi-phase, that folder becomes the run folder.

Tell the user the path in one line. Other routes keep the record in the conversation. The saved record is committed with the work, so it follows the glossary's rule: no secrets, personal data or `<your project's sensitive data classes>`. Where the user's words or an answer hold one, write a placeholder such as `<name>` in its place.

```
# Kickoff: <slug>
## The user's words
<the request, verbatim; private details replaced by placeholders>
## Translation
<the goal in project terms: exact routes, tables, functions, components and files>
## Scope
In: <…>  Out: <…>
## Acceptance
<numbered; each one observable on a named surface>
## Invariants touched
<by name, from the `## Standing invariants` section of the root CLAUDE.md, when it has one>
## Terms
<the user's phrase → the term, one per line; mark the ones new to the glossary>
## Questions and answers
<each question asked and its answer, verbatim, with the same placeholders; each assumption made without asking>
```

Briefs draw on the record: GOAL and ACCEPTANCE come from its Translation and Acceptance, and every brief names things by their glossary term.

## Writing to the user

- Use everyday words and short sentences. Describe a thing by what the user sees or does on screen, not by its identifier.
- The plain summary has four parts: what you understood, what is in and what is out, what you assumed, and your questions.
- Keep the exact terms in the record and the briefs. Where a term can't be avoided, explain it in everyday words in the same sentence.
- This holds for every reply in the run. The finish still lists files and checks as facts, but explains each outcome plainly.

## Growing the glossary

- Add an entry as soon as you learn a term, a phrase of the user's or a confusable pair: at kickoff, mid-run or at the finish. Don't ask first.
- Write one dated line per entry, in the shape the header of `glossary.md` gives. Confirm a `Where:` path in the code before you write it, then run `python3 .claude/skills/asfritecxflow/scripts/check-glossary.py .`, which fails on a cited path or name that doesn't exist.
- A phrase of the user's goes in the Phrasebook in `glossary.md`, quoted as they said it. A name, an engineering term or a confusable pair goes in its area file.
- No secrets, personal data or `<your project's sensitive data classes>`, in any entry or example.
- Agents propose entries in PROPOSED KNOWLEDGE UPDATES. Those land in the inbox and follow `references/knowledge-proposals.md`.
- A rename or a removed feature makes an entry stale, so the staleness audit covers the glossary (`references/skill-staleness-audit.md`).
- The finish names the new entries in one plain line.
- A new area gets its own file under `docs/agent-knowledge/glossary/` and a row under Areas in `glossary.md`. Split an area file in two when it passes about 80 lines. To seed an area, one reader lists its names, engineering terms, screen wording and confusable pairs from the code, a different reader checks each entry against the code, and the checker must pass.

## Done when

- The user has the plain summary, and has said OK where the gate requires it.
- The record is saved where the gate requires it.
- Every new term is in the glossary.

## Keep in sync

- The gate table follows the router table in `SKILL.md`: a new route needs a row here.
- The header of `docs/agent-knowledge/glossary.md` owns the entry shapes.
- The Codex twin (if installed) is `.agents/skills/asfritecxflow/references/kickoff.md`.
