#!/usr/bin/env python3
"""The edit stop, run by worktree-only.sh with the hook JSON on stdin: exit 10 refuses, exit 0 lets it run.
Refused: a file in this repository's main checkout that git doesn't ignore, outside docs/agent-knowledge/;
and git's own settings and hooks, which count for every worktree."""
import json
import os
import subprocess
import sys

REFUSE = 10
# An inherited one of these would make git answer about another repository than the folder asked.
GIT_PLACES = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE")
MESSAGE = """EDIT STOPPED: this file is in the main checkout, and every change is made in a worktree.
  {}
Way out: make the change in a worktree (.claude/skills/asfritecxflow/references/worktree-runs.md).
A shell command that changes the file instead breaks the same rule.
Work the user keeps in the main checkout is moved into the worktree, not edited here.
"""
GIT_MESSAGE = """EDIT STOPPED: this file belongs to git itself, and it counts for every copy of this project.
  {}
Ask the user before any change here (.claude/skills/asfritecxflow/references/worktree-runs.md).
A shell command that changes the file instead breaks the same rule.
"""


def git(folder, *args):
    env = {name: value for name, value in os.environ.items() if name not in GIT_PLACES}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    try:
        return subprocess.run(["git", "-C", folder, *args], env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        return None


def places(folder, *what):
    """The folders git names for the rev-parse options `what`, asked from `folder`; None when it can't say."""
    done = git(folder, "rev-parse", *what)
    if done is None or done.returncode != 0:
        return None
    lines = os.fsdecode(done.stdout).splitlines()
    if len(lines) != len(what):
        return None
    return [os.path.realpath(os.path.join(folder, line)) for line in lines]


def same(first, second):
    # By what lies on disk, not by spelling: macOS opens /users/... as /Users/...
    try:
        return os.path.samefile(first, second)
    except OSError:
        return False


def under(path, folder):
    while path != os.path.dirname(path):
        path = os.path.dirname(path)
        if path == folder or same(path, folder):
            return True
    return False


def refused(path):
    """The message that refuses `path`, which is absolute and has its links resolved; None lets it through."""
    # The project is the folder that holds .claude; its links stay as they are, because .claude itself may be one.
    project = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    mine = places(project, "--git-common-dir", "--show-toplevel")
    if not mine:
        return None
    own, own_top = mine
    settings = os.path.join(own, "config")
    if (path == settings or same(path, settings) or under(path, os.path.join(own, "hooks"))
            or os.path.basename(path).lower() == "config.worktree" and under(path, own)):
        return GIT_MESSAGE
    folder = os.path.dirname(path)
    while not os.path.isdir(folder):
        folder = os.path.dirname(folder)
    theirs = places(folder, "--git-dir", "--git-common-dir", "--show-toplevel")
    if not theirs:
        return None
    git_dir, common, top = theirs
    if not same(common, own) or not same(git_dir, common):
        return None
    # A project in a subfolder of its repository keeps its notes in that subfolder.
    inside = os.path.relpath(os.path.realpath(project), own_top)
    if under(path, os.path.normpath(os.path.join(top, inside, "docs", "agent-knowledge"))):
        return None
    # Without a commit there is no worktree to go to.
    head = git(folder, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    if head is None or head.returncode != 0:
        return None
    # 1 is "not ignored", which covers every tracked file; 0 is ignored and anything else is no answer.
    answer = git(folder, "check-ignore", "-q", "--", os.path.join(".", os.path.relpath(path, folder)))
    return MESSAGE if answer is not None and answer.returncode == 1 else None


def main():
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true":
        return 0
    try:
        data = json.loads(sys.stdin.buffer.read())
    except ValueError:
        return 0
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    if not isinstance(tool_input, dict):
        return 0
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not isinstance(path, str) or not path:
        return 0
    path = os.path.expanduser(path)
    if not os.path.isabs(path):
        cwd = data.get("cwd")
        if not isinstance(cwd, str) or not os.path.isabs(cwd):
            return 0
        path = os.path.join(cwd, path)
    path = os.path.realpath(path)
    message = refused(path)
    if not message:
        return 0
    sys.stderr.write(message.format(path))
    return REFUSE


if __name__ == "__main__":
    sys.exit(main())
