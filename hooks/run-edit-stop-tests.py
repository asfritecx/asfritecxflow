#!/usr/bin/env python3
"""The edit stop (worktree-only.sh and .py, which sit beside this file), in throwaway repositories.
Usage: python3 run-edit-stop-tests.py. Exit 0 only when every case holds; no real repository is touched."""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = Path(os.path.realpath(tempfile.mkdtemp(prefix="edit-stop-tests-")))
failures = []
count = 0
serial = 0

REFERENCE = ".claude/skills/asfritecxflow/references/worktree-runs.md"

(base / "home").mkdir()
(base / "tmp").mkdir()
# The Python that runs this file, under the name the wrapper calls: a version manager's python3 needs the real HOME.
PYTHON3 = f'#!/bin/sh\nexec {shlex.quote(sys.executable)} "$@"\n'
(base / "bin").mkdir()
(base / "bin" / "python3").write_text(PYTHON3, encoding="utf-8")
(base / "bin" / "python3").chmod(0o755)
# Built from nothing, so that the session running this can't lend its own variables to a case.
ENV = {
    "PATH": f"{base / 'bin'}{os.pathsep}{os.environ['PATH']}", "HOME": str(base / "home"), "TMPDIR": str(base / "tmp"), "LC_ALL": "C",
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CEILING_DIRECTORIES": str(base),
    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid", "GIT_TERMINAL_PROMPT": "0",
}


def git(folder, *args):
    done = subprocess.run(["git", *args], cwd=str(folder), env=ENV, text=True, capture_output=True, timeout=60)
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout.strip()


def case(name, ok, detail=""):
    global count
    count += 1
    if not ok:
        failures.append(f"{name}: {detail}" if detail else name)


def write(path, text="one\n"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def install(checkout):
    """Puts the two hook files where an installed project has them."""
    (checkout / ".claude" / "hooks").mkdir(parents=True)
    for name in ("worktree-only.sh", "worktree-only.py"):
        shutil.copy(HERE / name, checkout / ".claude" / "hooks" / name)


def start(folder):
    folder.mkdir(parents=True)
    git(folder, "init", "-q", "-b", "main")


class World:
    """A main checkout with two linked worktrees, a second repository and a folder outside every repository."""

    def __init__(self):
        global serial
        serial += 1
        top = base / f"w{serial}"
        self.main = top / "main repo"
        self.tree = self.main / ".claude" / "worktrees" / "run"
        self.side = top / "side tree"
        self.other = top / "other repo"
        self.outside = top / "outside"
        start(self.main)
        install(self.main)
        write(self.main / ".gitignore", ".claude/worktrees/\n.env\nbuild/\n*.log\n")
        for name in ("src/app.ts", "src/nb.ipynb", "docs/agent-knowledge/note.md", "docs/plan.md",
                     "src/docs/agent-knowledge/x.md", "docs/agent-knowledge-old/x.md", "kept.log"):
            write(self.main / name)
        git(self.main, "add", "-A")
        git(self.main, "add", "-f", "kept.log")
        git(self.main, "commit", "-qm", "start")
        git(self.main, "worktree", "add", "-q", "-b", "run", str(self.tree))
        git(self.main, "worktree", "add", "-q", "-b", "side", str(self.side))
        start(self.other)
        write(self.other / "src" / "app.ts")
        git(self.other, "add", "-A")
        git(self.other, "commit", "-qm", "start")
        write(self.outside / "file.txt")
        start(self.main / "nested")
        write(self.main / ".env")

    def call(self, stdin, hooks=None, env=ENV, start_in=None):
        """Runs the wrapper of a throwaway copy, never one of a real checkout."""
        path = (hooks or self.main) / ".claude" / "hooks" / "worktree-only.sh"
        if base not in path.parents:
            sys.exit(f"refusing to run {path}: outside {base}")
        return subprocess.run(["/bin/bash", str(path)], cwd=str(start_in or self.outside), env=env, input=stdin,
                              text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=60)


def payload(path, key="file_path", cwd=None, tool="Edit"):
    data = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {key: str(path)}}
    if cwd is not None:
        data["cwd"] = str(cwd)
    return json.dumps(data)


def said(done):
    return f"exit {done.returncode}, stderr {done.stderr.strip()[-200:]!r}"


def refused(name, world, path, **options):
    how = {k: options.pop(k) for k in ("key", "cwd", "tool") if k in options}
    done = world.call(payload(path, **how), **options)
    lines = done.stderr.strip().splitlines()
    told = (REFERENCE in done.stderr and "main checkout" in done.stderr and "shell command" in done.stderr
            and "moved" in done.stderr and len(lines) <= 6)
    case(f"{name} is refused", done.returncode == 2 and told and not done.stdout, said(done))


def gits_own(name, world, path, **options):
    done = world.call(payload(path), **options)
    lines = done.stderr.strip().splitlines()
    told = (REFERENCE in done.stderr and "belongs to git itself" in done.stderr and "Ask the user" in done.stderr
            and "shell command" in done.stderr and len(lines) <= 6)
    case(f"{name} is refused as git's own", done.returncode == 2 and told and not done.stdout, said(done))


def passes(name, world, path, **options):
    how = {k: options.pop(k) for k in ("key", "cwd", "tool") if k in options}
    done = world.call(payload(path, **how), **options)
    case(f"{name} goes through", done.returncode == 0 and not done.stderr and not done.stdout, said(done))


# (what it is, path below a checkout, payload key)
FILES = (
    ("a tracked file", "src/app.ts", "file_path"),
    ("a new file", "src/new.ts", "file_path"),
    ("a new file at the top", "NEW.md", "file_path"),
    ("a new file in a folder that doesn't exist yet", "src/a/b/c/new.ts", "file_path"),
    ("a new file under bracketed folder names", "src/(app)/[id]/page.tsx", "file_path"),
    ("a tracked notebook (notebook_path)", "src/nb.ipynb", "notebook_path"),
    ("a new notebook (notebook_path)", "src/new.ipynb", "notebook_path"),
    ("a new file with letters outside ASCII", "src/r\u00e9sum\u00e9 \u5e33.ts", "file_path"),
    ("a tracked file that matches an ignore rule", "kept.log", "file_path"),
    ("a plan under docs/", "docs/plan.md", "file_path"),
    ("a docs/agent-knowledge/ below another folder", "src/docs/agent-knowledge/x.md", "file_path"),
    ("a folder whose name only starts like the notes'", "docs/agent-knowledge-old/x.md", "file_path"),
    ("a path that leaves the notes by ..", "docs/agent-knowledge/../plan.md", "file_path"),
)


def main_and_worktrees():
    world = World()
    for what, name, key in FILES:
        refused(f"main checkout: {what}", world, f"{world.main}/{name}", key=key)
        passes(f"linked worktree inside: {what}", world, f"{world.tree}/{name}", key=key)
        passes(f"linked worktree beside: {what}", world, f"{world.side}/{name}", key=key)
    refused("main checkout: a Write", world, world.main / "src/app.ts", tool="Write")
    refused("the worktree's copy of the hook, a file of the main checkout", world, world.main / "src/app.ts",
            hooks=world.tree)
    passes("the worktree's copy of the hook, a file of its worktree", world, world.tree / "src/app.ts",
           hooks=world.tree)
    refused("a relative path from the main checkout's cwd", world, "src/app.ts", cwd=world.main)
    refused("a relative path from a subfolder's cwd", world, "app.ts", cwd=world.main / "src")
    refused("a relative path that climbs out of a worktree", world, "../../../../src/app.ts", cwd=world.tree / "src")
    passes("a relative path from a worktree's cwd", world, "src/app.ts", cwd=world.tree)
    passes("a relative path with no cwd to start from", world, "src/app.ts", cwd=None)


def left_alone():
    world = World()
    for what, path in (
        ("an ignored file", world.main / ".env"),
        ("a new ignored file", world.main / "src/trace.log"),
        ("a file in an ignored folder that doesn't exist yet", world.main / "build/a/b.js"),
        ("a note", world.main / "docs/agent-knowledge/note.md"),
        ("a new note", world.main / "docs/agent-knowledge/new.md"),
        ("a new note in a folder that doesn't exist yet", world.main / "docs/agent-knowledge/new/er/n.md"),
        ("a file of another repository", world.other / "src/app.ts"),
        ("a new file of another repository", world.other / "new.ts"),
        ("a file of a repository that lies inside the main checkout", world.main / "nested/new.ts"),
        ("a file outside every repository", world.outside / "file.txt"),
        ("a new file outside every repository", world.outside / "a/b.txt"),
        ("a file of git's own folder that isn't a setting or a hook", world.main / ".git/info/exclude"),
        ("a message file in git's own folder", world.main / ".git/MESSAGE"),
        ("another repository's git settings", world.other / ".git/config"),
        ("another repository's hook", world.other / ".git/hooks/pre-commit"),
    ):
        passes(f"{what}", world, path)
    for what, path in (
        ("an installed hook", world.main / ".git/hooks/pre-commit"),
        ("a new file in a new folder below the hooks", world.main / ".git/hooks/a/b"),
        ("git's settings", world.main / ".git/config"),
        ("git's settings through a worktree's ..", world.tree / "../../../.git/config"),
        ("git's settings for the main checkout alone", world.main / ".git/config.worktree"),
        ("git's settings for one worktree", world.main / ".git/worktrees/run/config.worktree"),
    ):
        gits_own(f"{what}", world, path)
        gits_own(f"{what}, by a worktree's copy of the hook", world, path, hooks=world.tree)
        passes(f"CLAUDE_CODE_REMOTE=true: {what}", world, path, env=dict(ENV, CLAUDE_CODE_REMOTE="true"))
    at_home = dict(ENV, HOME=str(world.main.parent))
    refused("a path that starts with ~", world, "~/main repo/src/app.ts", env=at_home, cwd=world.tree)
    refused("a notebook's path that starts with ~", world, "~/main repo/src/nb.ipynb", env=at_home, cwd=world.tree,
            key="notebook_path")
    passes("a worktree's file by a path that starts with ~", world, "~/side tree/src/app.ts", env=at_home, cwd=world.main)
    passes("a note by notebook_path", world, world.main / "docs/agent-knowledge/n.ipynb", key="notebook_path")
    cloud = dict(ENV, CLAUDE_CODE_REMOTE="true")
    for what, name, key in FILES:
        passes(f"CLAUDE_CODE_REMOTE=true: {what}", world, f"{world.main}/{name}", key=key, env=cloud)
    refused("CLAUDE_CODE_REMOTE=false", world, world.main / "src/app.ts", env=dict(ENV, CLAUDE_CODE_REMOTE="false"))
    lent = dict(ENV, GIT_DIR=str(world.other / ".git"), GIT_WORK_TREE=str(world.other),
                GIT_COMMON_DIR=str(world.other / ".git"), GIT_INDEX_FILE=str(world.other / ".git/index"))
    refused("git's place variables naming another repository", world, world.main / "src/app.ts", env=lent)
    passes("git's place variables, a file of a worktree", world, world.tree / "src/app.ts", env=lent)
    refused("the hook run from another repository's folder", world, world.main / "src/app.ts", start_in=world.other)
    passes("the hook run from the main checkout, a file of a worktree", world, world.tree / "src/app.ts", start_in=world.main)


def links():
    world = World()

    def link(at, to):
        at.symlink_to(to)
        return at

    into_main = link(world.tree / "into-main", world.main / "src")
    refused("a folder link in a worktree that points into the main checkout", world, into_main / "app.ts")
    refused("a new file behind that link", world, into_main / "new/er.ts")
    one = link(world.tree / "one.ts", world.main / "src/app.ts")
    refused("a file link in a worktree that points into the main checkout", world, one)
    dangling = link(world.tree / "later.ts", world.main / "src/later.ts")
    refused("a link in a worktree to a main file that isn't there yet", world, dangling)
    gits_own("a link in a worktree to an installed hook", world,
             link(world.tree / "hook", world.main / ".git/hooks/pre-commit"))
    refused("a link outside every repository into the main checkout", world,
            link(world.outside / "l.ts", world.main / "src/app.ts"))
    refused("a link among the notes that points at code", world,
            link(world.main / "docs/agent-knowledge/l.ts", world.main / "src/app.ts"))
    passes("a folder link in the main checkout that points into a worktree", world,
           link(world.main / "into-tree", world.tree / "src") / "app.ts")
    passes("a file link in the main checkout that points into a worktree", world,
           link(world.main / "src/theirs.ts", world.tree / "src/app.ts"))
    passes("a link in a worktree that points at a note", world,
           link(world.tree / "note.md", world.main / "docs/agent-knowledge/note.md"))


def subfolder_project():
    world = World()
    mono = base / "mono repo"
    app, tree = mono / "apps" / "one", mono / "apps" / "one" / ".claude" / "worktrees" / "run"
    start(mono)
    install(app)
    write(app / ".gitignore", ".claude/worktrees/\n")
    for name in ("apps/one/src/app.ts", "apps/one/docs/agent-knowledge/note.md", "apps/two/app.ts",
                 "docs/agent-knowledge/note.md"):
        write(mono / name)
    git(mono, "add", "-A")
    git(mono, "commit", "-qm", "start")
    git(mono, "worktree", "add", "-q", "-b", "run", str(tree))
    refused("project in a subfolder: its own file", world, app / "src/app.ts", hooks=app)
    refused("project in a subfolder: a file of the rest of the repository", world, mono / "apps/two/app.ts", hooks=app)
    refused("project in a subfolder: the top folder's notes, which aren't its own", world,
            mono / "docs/agent-knowledge/note.md", hooks=app)
    passes("project in a subfolder: a note", world, app / "docs/agent-knowledge/note.md", hooks=app)
    passes("project in a subfolder: a new note", world, app / "docs/agent-knowledge/a/new.md", hooks=app)
    passes("project in a subfolder: its file in a worktree", world, tree / "apps/one/src/app.ts", hooks=app)
    refused("project in a subfolder, a worktree's copy of the hook: its own file", world, app / "src/app.ts",
            hooks=tree / "apps/one")
    passes("project in a subfolder, a worktree's copy of the hook: a note", world,
           app / "docs/agent-knowledge/note.md", hooks=tree / "apps/one")


def linked_claude_folder():
    world = World()
    dotfiles, project = base / "dotfiles", base / "linked project"
    start(dotfiles)
    install(dotfiles)
    git(dotfiles, "add", "-A")
    git(dotfiles, "commit", "-qm", "start")
    start(project)
    write(project / "src/app.ts")
    write(project / "docs/agent-knowledge/note.md")
    (project / ".claude").symlink_to(dotfiles / ".claude")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "start")
    refused("a .claude that links into another repository: a file of the project", world, project / "src/app.ts",
            hooks=project)
    passes("a .claude that links into another repository: a note", world, project / "docs/agent-knowledge/note.md",
           hooks=project)
    gits_own("a .claude that links into another repository: git's settings", world, project / ".git/config", hooks=project)


def no_commit_yet():
    young = World()
    fresh = base / "fresh repo"
    start(fresh)
    install(fresh)
    passes("a new file in a repository without a commit", young, fresh / "src/app.ts", hooks=fresh)
    write(fresh / "README.md")
    git(fresh, "add", "-A")
    git(fresh, "commit", "-qm", "start")
    refused("the same file after the first commit", young, fresh / "src/app.ts", hooks=fresh)


def capitals():
    (base / "CaseProbe").mkdir()
    if not (base / "caseprobe").exists():
        print("note: this file system tells capitals apart, so the cases about them are left out")
        return
    world = World()
    loud = str(world.main).replace("main repo", "MAIN Repo")
    refused("capitals: the main checkout's folder spelt another way", world, f"{loud}/src/app.ts")
    refused("capitals: a new file in a new folder of that spelling", world, f"{loud}/SRC/a/new.ts")
    gits_own("capitals: git's settings spelt another way", world, f"{loud}/.GIT/Config")
    gits_own("capitals: a hook spelt another way", world, f"{loud}/.Git/Hooks/pre-commit")
    passes("capitals: the notes spelt another way", world, f"{loud}/Docs/Agent-Knowledge/note.md")
    passes("capitals: a worktree spelt another way", world, f"{loud}/.Claude/Worktrees/RUN/src/app.ts")
    passes("capitals: an ignored file spelt another way", world, f"{loud}/.ENV")


def fake_bin(name, **scripts):
    """A PATH folder holding only what the wrapper needs, plus the stand-ins given."""
    folder = base / name
    folder.mkdir()
    for tool in ("bash", "dirname", "git", "python3"):
        if tool not in scripts:
            found = base / "bin" / "python3" if tool == "python3" else shutil.which(tool)
            (folder / tool).symlink_to(found)
    for tool, text in scripts.items():
        if text is not None:
            write(folder / tool, "#!/bin/sh\n" + text)
            (folder / tool).chmod(0o755)
    return dict(ENV, PATH=str(folder))


def faults():
    world = World()
    target = world.main / "src/app.ts"

    def through(name, stdin=None, **options):
        done = world.call(payload(target) if stdin is None else stdin, **options)
        case(f"{name}: the wrapper exits 0", done.returncode == 0 and not done.stdout, said(done))

    refused("control: only what the wrapper needs on the PATH", world, target, env=fake_bin("bare"))
    through("python3 off the PATH", env=fake_bin("no-python", python3=None))
    through("git off the PATH", env=fake_bin("no-git", git=None))
    through("a git that fails", env=fake_bin("bad-git", git="exit 128\n"))
    through("a git that says something unreadable", env=fake_bin("odd-git", git="echo what\n"))
    started = time.monotonic()
    through("a git that hangs", env=fake_bin("slow-git", git="exec /bin/sleep 30\n"))
    case("and it doesn't wait for that git", time.monotonic() - started < 9, f"{time.monotonic() - started:.1f}s")
    for what, text in (
        ("a payload that isn't JSON", "not json"), ("an empty payload", ""), ("a list", "[1]"),
        ("a payload nested past reading", "[" * 100000), ("no tool_input", "{}"),
        ("a tool_input that is no object", '{"tool_input": 5}'), ("no path", '{"tool_input": {}}'),
        ("a path that is no string", '{"tool_input": {"file_path": 7}}'),
        ("a path with a NUL", json.dumps({"tool_input": {"file_path": f"{world.main}/a\0b"}})),
    ):
        through(what, stdin=text)

    broken = World()
    with open(broken.main / ".claude" / "hooks" / "worktree-only.py", "a", encoding="utf-8") as handle:
        handle.write("\ndef (:\n")
    done = broken.call(payload(broken.main / "src/app.ts"))
    case("a syntax error in worktree-only.py: the wrapper exits 0",
         done.returncode == 0 and "SyntaxError" in done.stderr, said(done))
    (broken.main / ".claude" / "hooks" / "worktree-only.py").unlink()
    done = broken.call(payload(broken.main / "src/app.ts"))
    case("worktree-only.py gone: the wrapper exits 0",
         done.returncode == 0 and "worktree-only.py" in done.stderr, said(done))


def section(function):
    try:
        function()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        case(f"{function.__name__} could not run", False, str(error))


try:
    for function in (main_and_worktrees, left_alone, links, subfolder_project, linked_claude_folder, no_commit_yet, capitals, faults):
        section(function)
finally:
    shutil.rmtree(base, ignore_errors=True)

for line in failures:
    print("FAIL", line)
print(f"{count} cases, {len(failures)} wrong")
sys.exit(1 if failures else 0)
