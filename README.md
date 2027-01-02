# asfritecxflow

A way of working for [Claude Code](https://claude.com/claude-code) and [Codex](https://developers.openai.com/codex) on real projects. You describe what you want in everyday words. The assistant repeats it back, plans it, gives well-defined pieces to helper agents, has the result reviewed, and tells you plainly what it did and didn't check.

**Last updated: 2027-01-02.** New: it questions a request before it starts, and it changes nothing before your OK, however small the job.

## What it does

- **It checks that it understood you.** Every task starts with a short summary in plain words, which also says how it will be done and which helpers will run. Before it changes any file, it waits for your OK, however small the change.
- **It questions the request.** Is the fault really there? Does the thing exist already? Is there a simpler way? If it has a doubt, it tells you first, with the reason. When you ask how something could be done, you get an answer, not a change.
- **It learns your words.** A glossary in your project matches what you call things with their exact names in the code, so the next request goes faster.
- **It follows a fixed set of steps.** There are ten step lists ("playbooks"), for example for a bug fix, a feature or a review.
- **It uses helper agents.** Some only read, some write, and some only review. The main conversation makes the decisions and checks their work.
- **It looks before anything goes public.** One agent, the release guardian, opens the finished files and looks for your name, your computer's details, keys and words you listed as private. It tells you whether it is ready. You say yes, and then it publishes exactly what it checked. At the first release it gets to know your project, and it writes its own small check scripts there, so that each later check is shorter.
- **It keeps your folder clean.** Every change is made in a separate working copy (a git worktree) until you accept it.
- **It doesn't lose lessons.** What an agent learns is put in an inbox, and each entry is accepted, rejected or put off with a reason.
- **You decide what is final.** It asks before it commits, unless you allowed that for long jobs. Merging and pushing always wait for you.

## Install

You need git and `python3`. In your project's folder:

```bash
git clone https://github.com/asfritecx/asfritecxflow.git
```

Then start your assistant there and tell it what to do:

- **Claude Code:** "Follow `asfritecxflow/DEPLOY.md` to install the workflow in this project."
- **Codex:** "Follow `asfritecxflow/DEPLOY-CODEX.md` to install the workflow in this project."
- **Both:** "Follow `asfritecxflow/DEPLOY.md` and `asfritecxflow/DEPLOY-CODEX.md`."

The assistant asks a few questions first, puts everything in place, and removes the downloaded folder at the end. Restart it afterwards, so that it loads the new files.

### Two safety stops, off unless you say yes

The Claude Code install asks you about each one:

- **Edit stop:** Claude is refused when it tries to edit a file directly in your main folder. Changes have to go through a working copy.
- **Git guard:** blocks git commands that can throw away work, such as `reset`, `restore` and `stash`. You can still run them yourself.

The install tests each one that you choose. Those tests need git 2.28 or newer, and the git guard's test also needs a small tool called `jq`.

In Codex the same two rules are written down, but nothing enforces them.

## Use

- **Claude Code:** type `/asfritecxflow` and what you want, for example `/asfritecxflow The export button does nothing on my phone`.
- **Codex:** mention `$asfritecxflow` in your request.

Small questions and one-line fixes don't need it. Anything that becomes public does, however small. When you start it by name, it always tells you first what it understood.

### Your private words

The release guardian finds your name, your account and your keys by itself. It can't know other things that are private to you, such as a client's name. Write those in `~/.config/release-guardian/private-words.txt`, one per line. The file stays on your computer, outside every project.

It isn't perfect: it can't read words drawn in a picture, and it doesn't know a private word that isn't on your list. It tells you what it couldn't check. And it's an instruction that your assistant follows, not a lock: nothing stops a publish that goes past it.

## The agents

| Agent | Does | Can change files |
|---|---|---|
| `code-digester` | Reads a part of the project and sums it up. The default reader. | no |
| `deep-analyst` | Works out hard problems that span many files. | no |
| `research-specialist` | Looks things up on the web, and suggests notes with sources for the project to keep. | no |
| `code-developer` | Writes code and documents that need decisions. | yes |
| `bulk-editor` | Makes exact, fully described edits. | yes |
| `code-reviewer` | Looks for mistakes after every code change. | no |
| `adversarial-reviewer` | Questions the approach itself. | no |
| `skill-auditor` | Finds instructions that a change has made out of date. | no |
| `release-guardian` | Checks everything before it becomes public, and publishes it after you say yes. | only its notes on releases and its own check scripts |
| `asfritecxflow-sync` | Checks that the workflow's own files agree with each other. | no |

You can add an expert for each part of your project. `DEPLOY.md` says how.

Each agent's file says which model it uses, in the line that starts with `model`: under `agents/` for Claude Code and under `codex/agents/` for Codex. In Claude Code, `deep-analyst` uses the most expensive one, so change that first if cost matters. [`rules/agents-roster.md`](rules/agents-roster.md) explains the choices.

## What's in the folder

| Folder or file | What it is |
|---|---|
| [`DEPLOY.md`](DEPLOY.md), [`DEPLOY-CODEX.md`](DEPLOY-CODEX.md) | The install guides, written for your assistant to follow |
| `skills/` | The workflow itself, with its playbooks |
| `agents/` | The ten agents |
| `rules/` | Five rules for Claude Code: two always load, three only when they apply |
| `hooks/` | The inbox, the two safety stops, and their tests |
| `knowledge/` | Starter notes: the glossary, the inbox, the release profile and three research notes |
| `codex/` | The Codex version of the skill, agents and rules |

## Suggestions and problems

Please open an issue. The files here are made from a private source, so a change made directly in this repository would be lost at the next update.

## License

[MIT](LICENSE)
