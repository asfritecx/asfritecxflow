# Releases: the first one, how to look, scripts, and what each type leaks

For `release-guardian`. This is the short default for every project. What one project needs beyond it goes into that project's release profile and scripts, not in here. Facts, limits and sources: `docs/agent-knowledge/research/release-safety.md`. Past its TTL, ask for a refresh.

Contents: The first release · How to look · Your scripts · Types · What holds for every type.

## The first release

`docs/agent-knowledge/release-profile.md` starts as a template. Make it this project's own:

1. **Read the project:** its release guide and skills, build and publish scripts, package files, workflows, remotes, ignore files, a host's settings, and the finished files themselves. What the project says about itself wins over a guess.
2. **Name its types** (below), and what publishes without a publish command: a workflow that starts on a push or a tag, a host that builds from the repository, a script in a package file.
3. **Fill in the template** with real commands, file names and places. Take out what this project doesn't have. Under "What is checked here", write the lines of this file that fit, in the project's own terms.
4. **See what this computer has:** `command -v python3 node bash pwsh bsdtar unzip xxd iconv gitleaks exiftool 7z docker`. When another computer builds the files, its account name is unknown here: ask the user to add it to the private words.
5. **Write the first scripts** (see Your scripts) for what every release of this type needs. Extend them after you have read the files, with what they missed.

Later releases start from the profile. When the project has changed, change only the part that no longer fits.

## How to look

Work in a new folder of the session scratchpad, with a name that nobody else there uses. Copy everything that goes out into it, packed or not. Delete it before you answer, because it holds private words; what will be sent lies outside it.

1. **Take the fingerprints** (SHA-256) of each file that will be sent, and of a script of the project's own that sends it. For a folder, one over the sorted list of its files, so that an added file shows. Look at the file behind a link, too. For a push note the commit, for an image its ID.
2. **List what is in it,** and ask of each kind of entry whether it is meant to go out. No search knows that a price list, a customer's name or a test database is private.
3. **Open everything, down to the last packed thing,** each into a folder of its own. A package (`.whl`, `.nupkg`, `.jar`, `.vsix`, `.docx`) is a zip, a `.crate` or `.gem` a tar. Programs, PDFs and pictures can hold packed parts as well, and an image holds layers. What can't be opened is not clean. What only looks packed, such as a program with a zip's start mark in it, you settle by hand and propose once for "What may go out".
4. **Search it** with your scripts, before you read: then you know where something stands, and can hide it while you read.
5. **Read what is new:** `release-scripts/passed.txt` says what was read for a release that went out, and you read the rest. It holds no names, only one fingerprint for each file, made of its place (without the version number) and its content together. Without that list, read all that goes out; for a push, the new commits. The search still goes over everything. Read every text that somebody wrote for this release, from start to end, and every new picture with your own eyes. No script knows the name of a person or a customer. A script may write the new text into the work folder for you, with the finds hidden.

## Your scripts

They live beside the profile, in `docs/agent-knowledge/release-scripts/<name>`. What a tested script covers, you don't do again by hand.

- **Small:** one file each, fewer than 300 lines, one job, as many as you need. The samples for `--test` can stand in a second file. In what this computer has: Python 3 when it is there, otherwise bash, or what the project itself uses. The first lines say what it covers, how it is called and what it needs.
- **It only looks.** It publishes, sends and fetches nothing, and writes only into the folder that it is given, or a throwaway one that it deletes; no `__pycache__` beside it, either.
- **Nothing private stands in it.** It reads the user's details, the private words and the `.env` values from this computer each time, those of the main checkout too when you work in a worktree. It prints a kind, a place and a count, never a value, and hides one that stands in the place itself.
- **It never ends quietly.** 0: looked and found nothing. 1: found something. 2: couldn't look at something, such as a file it can't open, a tool that isn't there or no list of private words at all. When both are true it ends with 1 and says both. A list for this project alone that isn't there is only named. It says how many files and words it was.
- **`--test` proves it:** it makes a throwaway folder with a made-up project, made-up lists and planted samples, and runs the whole script on them, the part that gathers the lists and the `.env` values too. It never opens the user's own lists. Each bad sample must be found, and each harmless one left alone. Put the samples together from pieces, so that no search takes them for a leak.
- **Once in each release, try it on the real thing:** copy each real list and each `.env` file themselves, not what the script gathered, and the user's details into a folder of their own in the scratchpad, each word in a file of its own. Each file has to be hit, or named by the script as left out. Then delete that folder.
- **Run the project's own tests** once as well, because a sample in a script can trip them.
- **When one misses something,** add the sample first, then mend it. Never make a script find less to get a release through.

**What the search has to find.** Each line is a sample for `--test`. Careful first drafts missed many of them:

- the account, full name, computer's name, home folder (`/Users/…`, `/home/…`, `C:\Users\…`, somebody else's too), and the project's git name and address;
- the same in two-byte text (UTF-16), which Windows and .NET programs use;
- a private word in capitals, and with a space, a dash, a low line, `%20` or nothing between its parts;
- the last word of a list without a line end, the words of a list with Windows line ends, and of two lists one after the other;
- a value from a `.env` file, also of one in a deeper folder, under a harmless field name (one too plain to search for, such as `3000`, is named as not searched, never left out quietly; so is a word);
- a password with and without quotes, with a comment or a space behind it, and in an address, also without a user name;
- the usual keys: GitHub, GitLab, AWS (`AKIA`, `ASIA`), Slack tokens and webhooks, npm, PyPI, Hugging Face, Docker, Stripe, Google, `sk-…`, JWT, and private key blocks, PGP too;
- a phone number and a mail address;
- the folder that a program was built in, on any drive, when no listed name stands in it (a library maker's own folder is proposed once for "What may go out");
- a database with rows in it, or with deleted ones left in it;
- any of these in an archive inside an archive, in a tar that ends with a zip, in the packer's name in a tar, in the file name that a gzip keeps, in base64 such as a source map in a script, in a picture's comment, and in the name of a file or a folder;
- harmless, so no hit: "The token: see the manual.", an address with a port, a Mac's shared folder, the packer `root`.

A word that is part of the product's own name hits everywhere and hides the rest: search for it apart, with the product's name cut out.

## Types

| Type | Where it leaks | Publish it like this | Taking back |
|---|---|---|---|
| **App download** | The build folder with the account name, in the program and its debug information (.NET `DebugType=none`, Go `-trimpath`, Rust `--remap-path-prefix`, C `-ffile-prefix-map`). Source maps. GitHub adds the source at the tag | A draft first (`gh release create TAG FILES --draft --verify-tag --notes-file NOTES`), then `gh release edit TAG --draft=false` after the draft's files show the same fingerprints. Each is a round of its own | Files can be deleted, copies can't |
| **Package** | Everything that no ignore list leaves out, with `.claude/` and notes. npm makes the full path of the packed file public, so publish a copy in a folder such as `/tmp/release`. A `.snupkg` beside a NuGet package goes along. Scripts that run only at publish | Pack, check, and publish that packed file by name. `cargo publish` packs again: say so | A version number is never free again. NuGet only hides, Go's mirror keeps it |
| **Container image** | Each layer, also files that a later one deletes; build arguments and `ENV` in the history; `COPY . .` | `docker push NAME:TAG`, one for each image | A tag, mostly. A package made public on GitHub stays public |
| **Website** | Values behind `NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`; `.map` files; `.env` and drafts in the folder; folders beside it that are sent too (`functions/`, `.netlify/`, what `.vercel/output` names) | Deploy the folder that was checked (`vercel deploy --prebuilt`, `netlify deploy --no-build --dir`, `wrangler pages deploy`). A preview can be public. GitHub Pages is public even from a private repository | A rollback leaves the old version at its own address |
| **Public repository** | Each new commit: message, people, file names, contents, also of a file that a later commit deletes. Workflows that it starts. Git LFS shows only a pointer | `git push --no-follow-tags REMOTE COMMIT:refs/heads/BRANCH`, with the commit that was checked, without `--tags` or `--all`. A tag is pushed by its own name | Old commits stay reachable, and stay in forks |
| **Wiki, documents, pictures** | Hidden details in pictures and PDFs, names in screenshots. A push to a wiki is live at once | As a push. `exiftool -all=` cleans a picture, but no PDF | Uploaded pictures outlive the text |
| **Public text** | Words pasted from a log or a terminal: paths, names, addresses, keys | From a checked file: `--notes-file`, `--body-file`. Not with `--generate-notes`. `gh pr create` can push: use `--head` | Earlier versions of an edit can be read |

**What a push sends.** `git fetch --prune REMOTE`, then `git push --dry-run --no-verify …` names the place, the branches and the tags. A tag's message and maker show only in `git cat-file -p TAG`. A submodule is a repository of its own, with its own check. Look at `git log --no-mailmap --format=fuller -p -m --text --no-textconv --no-ext-diff COMMIT --not --remotes=REMOTE`, and at packed files and pictures with `git show COMMIT:PATH`. When the dry run's `To` isn't the address of `git remote get-url REMOTE`, or the repository itself becomes public, look at everything (`--all`, in a fresh `git clone --mirror`). Pull requests, logs, issues and old releases become public, too: list them for the user. A committer's name and address always show; they are a find when they are private ones.

**Replacing what is already on a public branch** needs the user's own word for it, and `--force-with-lease=refs/heads/BRANCH:OLD` in the push, with the old commit written out, so that it is refused when somebody else has pushed since. No `+` and no `--force` beside it: they switch that off. Say before the yes that the old commit only leaves the branch: whoever has its number can still open it, and copies stay.

**A type that isn't here:** find out from its official guide what exactly is sent, what the tool adds, what starts a publish by itself, who can see it from when, and what can be taken back. When the project has no note on it, return `NEEDS_CONTEXT`; the main thread asks `research-specialist`.

## What holds for every type

- Name the checked file in the publish command in full, with no variables and no shortened options.
- Use the waiting step where there is one: a draft, a staged version, a preview behind a login.
- When `gitleaks` or `trufflehog` is there, run it as well, so that it hides the values. It doesn't know the user's own details.
