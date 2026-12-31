#!/usr/bin/env python3
"""PreToolUse hook (Bash, Monitor, terminal panel): ask Niko before a few commands that can destroy work or data, and
before the Work Agent completes tasks or changes series.

Idea from garrytan/gstack (MIT) `careful`, written from scratch (Niko, 2026-12-27).

Asks before:  git push --force / -f / --force-with-lease / +ref, git reset --hard,
              DROP or TRUNCATE sent through a SQL client.
              `mmi_tasks.py apply` (work-agent-v1): shows what the preview will change; also any
              call of that script that isn't the plain documented one, and ways to its API key.
Denies:       a force-push that names main or master.
If the hook itself crashes, .claude/settings.json turns that into exit code 2, which blocks the command.
Best effort, not a security boundary: it does not see SQL inside files (psql -f), scripts
or migrations, no database tools outside the shell and no renamed copy of the task script.
"""
import importlib.util
import json
import re
import shlex
import sys
from pathlib import Path

SQL_CLIENTS = {"psql", "sqlite3", "mysql", "mariadb", "neonctl", "neon"}
SHELLS = {"bash", "sh", "zsh"}
WRAPPERS = {"sudo", "env", "command", "exec", "time", "nohup", "xargs", "then", "do", "else", "{", "!",
            "if", "elif", "while", "until"}
SQL_DESTRUCTIVE = re.compile(r"\b(?:DROP\s+(?:TABLE|DATABASE|SCHEMA|COLUMN|VIEW|INDEX)|TRUNCATE)\b", re.I)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^\s*\2\s*$", re.S | re.M)
FALLBACK = re.compile(r"git\b[^\n;&|]*\b(?:push\b[^\n;&|]*\s(?:--force|-[a-zA-Z]*f\b|\+\w)|reset\b[^\n;&|]*--hard)")
# Commands that start another command given as their arguments.
RUNNERS = {"timeout", "gtimeout", "nice", "caffeinate", "stdbuf", "setsid", "arch", "watch", "parallel", "find", "script", "doas"}
sys.dont_write_bytecode = True  # describe_preview() imports the script; leave no __pycache__ in the vault
TASK_SCRIPT = Path(__file__).resolve().parents[1] / "skills/work-agent/scripts/mmi_tasks.py"
TASK_KEY = "morgenmachich-work-agent"
TASK_MENTION = re.compile(r"mmi_task|work-agent/scripts")
KEY_READERS = {"find-generic-password", "find-internet-password", "dump-keychain", "export"}
# Commands that only read or version the script's file.
READ_ONLY = {"cat", "cd", "diff", "git", "grep", "head", "ls", "rg", "sed", "tail", "wc"}
# These change nothing that needs Niko's OK; everything else of the script asks.
TASK_COMMANDS_FREE = {
    "list", "show", "labels", "history", "create", "update", "reorder", "status", "undo", "series-list",
    "series-show", "series-create", "series-update", "series-pause", "series-resume", "-h", "--help",
    "propose", "proposals", "proposal-remove",  # a local list, no task changes
}
PYTHON = re.compile(r"python[\d.]*")
GIT_OPTS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree"}


def segments(command):
    """Split a command line into simple commands (lists of words)."""
    text = HEREDOC.sub(r"\3\n", command)
    text = re.sub(r"(?m)^\s*#.*$", "", text).replace("\\\n", " ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=";&|()\n`")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    current = []
    for token in lexer:
        if token and set(token) <= set(";&|()\n`"):
            if current:
                yield current
            current = []
        else:
            current.append(token)
    if current:
        yield current


def strip_prefix(words):
    i = 0
    while i < len(words) and (words[i] in WRAPPERS or re.match(r"^\w+=", words[i])):
        i += 1
    return words[i:]


def started(words):
    """The command itself, or behind `timeout 20`, `env -u X` and the like every command it could start."""
    if not words or not (words[0].startswith("-") or words[0].rsplit("/", 1)[-1] in RUNNERS):
        return [words]
    names = {"git", "eval"} | SHELLS | SQL_CLIENTS
    return [words[i:] for i, w in enumerate(words) if w.rsplit("/", 1)[-1] in names]


def check_started(words, command, depth):
    """git, SQL clients, and what a shell, `eval` or `$(…)` runs."""
    name = words[0].rsplit("/", 1)[-1] if words else ""
    if name == "git" or name.startswith("$"):
        found = check_git(words[1:])
        if found:
            return found
    if name in SQL_CLIENTS and SQL_DESTRUCTIVE.search(command):
        return "ask", "DROP/TRUNCATE deletes data or tables"
    inner = [w[w.index("$(") + 2:].rpartition(")")[0] for w in words if "$(" in w]
    if name == "eval":
        inner.append(" ".join(words[1:]))
    if name in SHELLS:
        scripts = [s for flag, s in zip(words[1:], words[2:]) if re.fullmatch(r"-[a-z]*c", flag)]
        inner += scripts[:1]
        if not scripts and FALLBACK.search(command) and not any(w.endswith("sh") for w in words[1:]):
            return "ask", "possible force-push or git reset --hard passed to a shell"
    result = None
    for text in inner:
        if depth < 3:
            found = check(text, depth + 1)
        else:
            found = ("ask", "nested too deeply to check") if FALLBACK.search(text) or TASK_MENTION.search(text) else None
        if found and (result is None or found[0] == "deny"):
            result = found
    return result


def check_git(args):
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GIT_OPTS_WITH_VALUE else 1
    if i >= len(args):
        return None
    sub, rest = args[i], args[i + 1:]
    if sub == "reset" and "--hard" in rest:
        return "ask", "git reset --hard discards uncommitted changes"
    if sub == "push":
        refs = [a for a in rest if not a.startswith("-")]
        forced = any(a.startswith("--force") or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a) for a in rest)
        if forced or any(r.startswith("+") for r in refs):
            targets = {r.lstrip("+").split(":")[-1].removeprefix("refs/heads/") for r in refs}
            if targets & {"main", "master"}:
                return "deny", "force-push to main/master"
            return "ask", "force-push overwrites the remote branch"
    return None


def describe_preview(preview_id):
    """The lines Niko sees, made by the script from the stored actions."""
    try:
        spec = importlib.util.spec_from_file_location("mmi_tasks", TASK_SCRIPT)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        lines = script.describe(script.load_preview(preview_id))
        return " | ".join(lines[:12]) + (f" | and {len(lines) - 12} more" if len(lines) > 12 else "")
    except Exception:  # a hook that fails must still ask
        return f"preview {preview_id[:20]} can't be read, so it is unclear what would change"


def key_question(words, command):
    """`security` calls that could print the Work Agent's key, also behind `timeout` and the like."""
    at = next((i for i, w in enumerate(words) if w.rsplit("/", 1)[-1] == "security"), None)
    if at is None:
        return None
    args = words[at + 1:]
    sub = next((a for a in args if a in KEY_READERS), None)
    literal = any(a == "-s" and re.fullmatch(r"[\w.-]+", b) for a, b in zip(args, args[1:]))
    if TASK_KEY in command or sub in ("dump-keychain", "export") or "-i" in args[:1] or (
            sub and not literal and any(re.fullmatch(r"-\w*[wg]", a) for a in args)):
        return "ask", "this could read the Work Agent's API key from the Keychain"
    return None


def check_tasks(words, command):
    """Everything that names the task script asks, except reading its file, its tests and the plain
    documented call `python3 [-I] …/mmi_tasks.py <command that needs no OK>`. A list of forbidden
    spellings would never be complete (security review, 2026-12-30)."""
    found = key_question(words, command)
    if found:
        return found
    rest = strip_prefix(words)
    name = rest[0].rsplit("/", 1)[-1] if rest else ""
    python = PYTHON.fullmatch(name)
    names_script = any(TASK_MENTION.search(w) for w in words)
    if not names_script:
        # The script may come in through a pipe, stdin, a variable or a here-document.
        runs_input = python and (len(rest) == 1 or "-c" in rest or "-" in rest or "<" in "".join(rest))
        shell_input = name in SHELLS and not any(re.fullmatch(r"-[a-z]*c", w) for w in rest)
        if (runs_input or shell_input) and (TASK_KEY in command or TASK_MENTION.search(command)):
            return "ask", "this goes around the Work Agent's task script. " + applied(command)
        return None
    if name in SHELLS and any(re.fullmatch(r"-[a-z]*c", w) for w in rest):
        return None  # check() looks inside
    nested = any(TASK_MENTION.search(w) and ("$(" in w or "`" in w) for w in words)
    if name in READ_ONLY and not nested:
        return None
    args = rest[2:] if python and rest[1:2] == ["-I"] else rest[1:] if python else rest
    file = args[0].rsplit("/", 1)[-1] if args else ""
    if python and file == "test_mmi_tasks.py":
        return None
    assigned = any(re.match(r"\w+=", w) for w in words[:len(words) - len(rest)])
    if file == TASK_SCRIPT.name:
        if args[1:2] == ["apply"]:
            return "ask", applied(command, args[2] if len(args) > 2 else "")
        if python and args[1:2] and args[1] in TASK_COMMANDS_FREE and not assigned and not nested:
            return None
    return "ask", "this is not the usual call of the Work Agent's task script. " + applied(command)


def applied(command, preview_id=None):
    """What an `apply` in this command changes; empty if there is none."""
    if preview_id is None:
        found = re.search(r"\bapply\W+([0-9a-f]{8})\b", command)
        if not found:
            return ""
        preview_id = found[1]
    return "MorgenMachIch: " + describe_preview(preview_id)


def check(command, depth=0):
    """Return (decision, reason) or None. A deny wins over an ask."""
    result = None
    try:
        parts = list(segments(command))
    except ValueError:
        if FALLBACK.search(command):
            return "ask", "possible force-push or git reset --hard (command could not be parsed)"
        if TASK_MENTION.search(command) or TASK_KEY in command:
            return "ask", "possible change in MorgenMachIch (command could not be parsed)"
        return None
    for raw in parts:
        tasks = check_tasks(raw, command)
        for found in [tasks, *(check_started(w, command, depth) for w in started(strip_prefix(raw)))]:
            if found and (result is None or found[0] == "deny"):
                result = found
    return result


def main():
    try:
        command = (json.load(sys.stdin).get("tool_input") or {}).get("command") or ""
    except (ValueError, AttributeError):
        print("Guard: the hook input can't be read, so the command is blocked.", file=sys.stderr)
        return 2  # only exit code 2 blocks
    found = check(command)
    if found:
        decision, reason = found
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": f"Guard: {reason}.",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
