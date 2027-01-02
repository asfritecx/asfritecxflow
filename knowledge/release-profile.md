# Release profile

What this project publishes, where, and how. At the first release `release-guardian` reads the project and turns this template into the project's own; later it keeps it up to date. Nothing private belongs in here: git tracks it, and in a public repository everybody can read it. Private words have their own list, `~/.config/release-guardian/private-words.txt`, outside every project.

**State:** not filled in yet. The first release starts with this.

## What goes out

| What | Type of release | Where, and who can see it | Made by | Sent by |
|---|---|---|---|---|
| `<what people get>` | `<a type from release-types.md>` | `<address>`, `<everyone, or who>` | `<build or pack command>` | `<publish command>` |

**Publishes without a publish command:** `<a branch that a host builds, a workflow that starts on a tag, a script in package.json - or "nothing found", with what was looked at>`

## How a release goes here

`<the steps in order, with the waiting step, such as a draft; the project's own release guide, if it has one>`

## What is checked here

Each line starts as "by hand" and becomes a script when it can. The scripts lie in `release-scripts/` beside this file, with `passed.txt`, the fingerprints of what was read for a release that went out.

| What to look at | How |
|---|---|
| `<own details, private words, keys and passwords in the finished files>` | `<a script with its call, or: by hand>` |
| `<what only a person can judge: texts, pictures, what is meant to go out>` | by hand |

## What may go out

Finds that are meant to be public. One line each: what it is (the kind, never the value), the file it stands in, and why. `release-guardian` stops at everything else. Only the user decides about these lines.

- nothing yet

## What was learned

`<dated lines: what surprised us in a release, and what to look at next time>`
