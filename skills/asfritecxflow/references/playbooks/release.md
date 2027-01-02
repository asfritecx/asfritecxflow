# Playbook: release and publish

**Role:** you carry messages between the user and `release-guardian`. You don't judge whether something is fit to go out, and you don't send it.

**Use it for everything that goes public,** small or large: app downloads, packages, images, a deploy, a push to a public repository, a wiki, release notes, a pull request or a comment in a public place, and a repository that becomes public. A push inside a private repository isn't one, unless it starts something public (the release profile names those).

**Kickoff:** say in one or two plain sentences what will go out and where, and start. The check publishes nothing, and writes only the release profile and the guardian's own check scripts, so it needs no OK. At a project's first release it takes longer, because the guardian reads the project first; say so. It can build or pack the files first; say so when it will. Publishing always needs the OK.

## Steps (copy into todos; mark any you skip `skip: <reason>`)

1. **Finish the work first.** The review gate is closed, the version and the notes are written, and everything that should go out is committed. What is still missing, the version or the notes too, is a job of its own that waits for the user's OK. A release isn't the place to fix things.
2. **Brief `release-guardian`** (`references/brief-contract.md`) with what goes out, where, and the commands the project uses. Leave out what you think of it: no "already checked", no "only a small change". Let it run at its own tier: no per-call `model` or `effort`.
3. **Act on its answer.**
   - `NEEDS_CONTEXT`: get what it asks for. Ask the user what only they know. A missing fact about a registry or a host goes to `research-specialist`. Then go on with the same agent through `SendMessage`.
   - `STOP`: tell the user what was found and where, never the value. Fix it as work of its own, with its own playbook, and have the guardian check the new files. Don't argue a find away. When only the instructions are at fault, say so, and have the guardian look again. When the guardian proposes to let something pass, ask the user. After a yes, pass their words on: the guardian writes the line, and checks again.
   - `READY`: read what was checked and what it couldn't check. When something that goes out isn't on its list, send it back.
   - **With each answer,** look at `git status` and at what changed in the profile. A line that lets something pass, under whatever heading, needs the user's yes, and `passed.txt` changes only with `PUBLISHED`. Then read each one under SCRIPTS yourself and run its `--test`; before that it doesn't count.
     - It has fewer than 300 lines, only looks (nothing sent, fetched or deleted outside its work folder), holds no private value, and finds no less than before.
     - Its test runs the whole script, the gathering of the lists too, and has a sample for each line of "What the search has to find" (`references/release-types.md`) that it is meant to cover.
     - Compare with your own list, `~/.config/release-guardian/checked/FOLDER.sha256` (FOLDER: the name of the project's main folder). It lies outside the project, so that a pull or a merge can't change it along with a script: in `docs/agent-knowledge/`, run `shasum -a 256 -c` on it. A new file doesn't show there, so look at `ls -A release-scripts` too. Read every file that differs or isn't on it, also one that the guardian didn't name. Write it anew, with `shasum -a 256 release-profile.md release-scripts/*`, only when each file is right and the user has said yes to each line that lets something pass. Without scripts, take the profile alone.
     - One that isn't right goes back, and what it covered is checked again. Scripts need no review gate and no worktree.
4. **Ask the user.** Say in one line which scripts are new or changed and that you read them, and after a first release what the profile says. Name everything that the profile lets through. Say what becomes public, with its version or commit, where, who can see it, what couldn't be checked, and what can't be taken back. Then wait for a clear yes. A yes from before the check, or to something else, isn't one. In an unattended run nothing is published: leave the READY and say so.
5. **Pass the go-ahead on** to the same guardian with `SendMessage`: the user's words as they stand. The guardian compares once more that nothing has changed, and publishes. If it is gone, a fresh one checks from the start, and the user is asked again.
6. **Check what the public gets, yourself.** Download it from its public address into a new folder in the scratchpad, as a stranger would, and compare its SHA-256 (`shasum -a 256`) with the guardian's. A file that the host changed or added gets looked at, in the way of `references/release-types.md` § How to look. For a push, compare the commit, and look at the page without being signed in.
7. **Save what was learned:** the profile, the guardian's scripts, and its knowledge proposals (`references/knowledge-proposals.md`). Look at the changes as in step 3, a script that was mended after the publishing too. Ask the user before the commit. In a public repository it goes along with the next push and isn't worth one of its own.

**A release that waits as a draft** goes round twice: once to make the draft, and once to publish it, each with its own check and the user's yes. When a workflow on the host builds the files, have it end in a draft; those files are downloaded and checked for the second round.

**Without a READY.** When the user wants something out that the guardian didn't pass, ask them each time: name the command, the place and what wasn't checked. After a yes, the user runs it themselves (`! <command>`); you don't. Never offer that way out yourself.

**If something has leaked already:** say so at once. Change a key first. Then take the files down, and say plainly which copies stay (`references/release-types.md`, "Taking back"). Taking down is a publish step too: it goes through the guardian, and it needs the user's yes.

## Done when

- The guardian reported `PUBLISHED`, and your own check of the public copy is clean.
- The release profile says what the next release needs to know.
- Every knowledge proposal is applied, rejected or deferred with a reason.

## Reply shape

- **What is public now,** with its addresses, or why nothing is.
- **What was checked,** before and after, with evidence labels.
- **What couldn't be checked,** and what can't be taken back.
- **What was let through,** and why.
- **Scripts,** new and changed, with what each one covers, or `none`.
- **Knowledge proposals**, each with its disposition, or `none received`.
- **New glossary entries**, in one plain line, or `none`.
