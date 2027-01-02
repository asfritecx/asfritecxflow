# Playbook: session pickup and pause

**Role:** you own continuity. Resuming means picking up from what is verifiably true, not from what someone remembers. Pausing means leaving a state the next session can trust.

**Kickoff:** none on pickup, unless the job never got the user's OK: then it starts with the kickoff. When the trail doesn't say, ask. The run's `kickoff.md` is part of the trail (`references/kickoff.md`).

## Pickup steps (copy into todos; mark any you skip `skip: <reason>`)

1. **Find the run.** An unfinished run's folder is in its worktree: start with `git worktree list`. Otherwise look for the run folder under `docs/runs/`, the user's pointer, or any SessionStart branch context your project injects.
2. **Read the trail, which is authoritative:**
   - the run README's state table and recall capsule;
   - `kickoff.md`, when the run has one: it holds the request in exact terms;
   - `standing-orders.md`;
   - the tail of `decisions.tsv`.
3. **Read the tree:** `git status --porcelain`, `git diff --stat`, and `git log --oneline -10`. Match what's there against the trail.
4. **Read the knowledge-proposals inbox** (`docs/agent-knowledge/PROPOSALS.md`) of that worktree and of the main checkout. Pending entries are inherited work: dispose of each (`references/knowledge-proposals.md`) or carry it as `deferred` with a reason.
5. **Look for agents still in flight.** Before you re-dispatch work the pause note names, check whether its agent is still running or has already reported (`ListAgents`, where the session has it). Save a late report to the run folder before you triage it.
6. **Verify inherited claims on the real artifact** before building on them: re-run the one check that matters, or read the file. Don't redo work that is already verified.
7. **Write a spec for added work.** When the pickup message also adds work, it gets its own spec before code (`references/playbooks/multi-phase.md` step 4).
8. **State the next move** in one line and continue with the playbook the run was using.

## Pause steps

1. Stop at a safe boundary: no half-applied edit and no writer mid-run. Account for every dispatched agent, and list each one still in flight by name, with what its report is for.
2. Dispose of the knowledge proposals you can (`references/knowledge-proposals.md`). Leave the rest in the inbox as `deferred` with a reason, and put the pending count in the capsule's **Problems**.
3. Add a `decisions.tsv` row for the pause.
4. Write a **recall capsule** into the run README, or into the scratchpad for an ad-hoc session and then hand it to the user, since the scratchpad won't survive:
   - at most five bullets;
   - each thread tagged `[verified, uncommitted]`, `[in flight <branch>]`, `[waiting for the user's OK]`, `[planned]` or `[merged #N]`;
   - **Problems:** open issues, with evidence labels;
   - **Next move:** one line.
5. Update the README state table.

## Done when

- Pickup: the trail and the tree agree, and the next move is stated.
- Pause: the capsule, the trail row and the state table are all current.

## Reply shape

- **Where things stand:** the capsule.
- **Discrepancies** between the trail and the tree, if any.
- **Next move.**
- **Pending knowledge proposals**, by count.
