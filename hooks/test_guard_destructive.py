#!/usr/bin/env python3
"""Tests of guard_destructive.py. Run: python3 .claude/hooks/test_guard_destructive.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HOOK = Path(__file__).with_name("guard_destructive.py")
SCRIPT = ".claude/skills/work-agent/scripts/mmi_tasks.py"


def guard(command, state="/nonexistent-state"):
    out = subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps({"tool_input": {"command": command}}),
                         capture_output=True, text=True, env={**os.environ, "MMI_STATE_DIR": state}, check=True).stdout
    if not out:
        return None, ""
    answer = json.loads(out)["hookSpecificOutput"]
    return answer["permissionDecision"], answer["permissionDecisionReason"]


class Guard(unittest.TestCase):
    def decisions(self, expected, commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(guard(command)[0], expected)

    def test_old_rules_still_work(self):
        self.decisions("ask", ["git push --force origin x", "git push -f", "git push origin +x", "git reset --hard",
                               "psql -c 'DROP TABLE a'", "bash -c 'git reset --hard'"])
        self.decisions("deny", ["git push --force origin main"])
        self.decisions(None, ["git push", "git status", "grep 'DROP TABLE' x.sql", "ls"])

    def test_git_behind_other_commands(self):
        for bad in ("git push --force origin x", "git reset --hard HEAD~1"):
            self.decisions("ask", [
                f"timeout 20 {bad}", f"nice -n 5 {bad}", f"caffeinate -i {bad}", f"env -u X {bad}", f"sudo -u niko {bad}",
                f"X=1 {bad}", f"if {bad}; then echo ok; fi", f"while {bad}; do break; done", f"echo x | xargs -n1 {bad}",
                f"find . -maxdepth 0 -exec {bad} ;", f"eval '{bad}'", f"eval {bad}", f"timeout 5 bash -c '{bad}'",
                f"bash <<'E'\n{bad}\nE", f"echo '{bad}' | bash", f'echo "$({bad})"', f"G=git; $G {bad[4:]}",
                f"cd /x && timeout 20 /usr/bin/{bad}"])
        self.decisions("deny", ["timeout 20 git push --force origin main", "eval 'git push -f origin main'",
                                "env -u X git push origin +main", 'echo "$(git push -f origin master)"'])
        self.decisions("ask", ["timeout 9 psql -c 'DROP TABLE a'"])

    def test_text_about_git_is_not_disturbed(self):
        self.decisions(None, [
            "git commit -m 'never use git push --force'", "echo 'git reset --hard'", "grep -rn 'git push --force' wiki",
            "git commit -m \"$(cat <<'EOF'\ndocs: git push --force\nEOF\n)\"", "timeout 60 git push origin main",
            "timeout 60 git fetch", "find . -name '*.md' -exec grep -l git {} ;", "bash build.sh", "git reset HEAD x",
            "cat > note.md <<'E'\ngit reset --hard\nE", 'echo "$(git status -s)"', "git push -u origin 626-fix", "env"])

    def test_apply_asks_in_every_spelling(self):
        self.decisions("ask", [
            f"python3 -I {SCRIPT} apply 0a1b2c3d", f"/usr/bin/python3 -I /x/y/{SCRIPT} apply 0a1b2c3d",
            f"{SCRIPT} apply 0a1b2c3d", f"cd /tmp && python3 {SCRIPT} apply 0a1b2c3d",
            f"python3 {SCRIPT} list; python3 {SCRIPT} apply 0a1b2c3d", f"MMI_X=1 python3.14 {SCRIPT} apply 0a1b2c3d",
            f"bash -c 'python3 {SCRIPT} apply 0a1b2c3d'", f"echo $(python3 {SCRIPT} apply 0a1b2c3d)",
            f"python3 {SCRIPT} $CMD 0a1b2c3d", f"python3 {SCRIPT} ap\"ply\" 0a1b2c3d",
            f"python3 {SCRIPT} apply 'oops"])

    def test_only_the_plain_call_passes(self):
        call = f"python3 -I {SCRIPT} apply 0a1b2c3d"
        self.decisions("ask", [
            f"timeout 20 {call}", f"nice {call}", f"caffeinate -i {call}", f"env -u X {call}", f"sudo -u niko {call}",
            f"eval '{call}'", f"uv run {SCRIPT} apply 0a1b2c3d", f"echo 0a1b2c3d | xargs -n1 python3 -I {SCRIPT} apply",
            f"find . -maxdepth 0 -exec {call} ;", f"if {call}; then echo ok; fi", f"while {call}; do break; done",
            f"bash <<'E'\n{call}\nE", f"echo '{call}' | bash", f"cp {SCRIPT} /tmp/x.py && python3 /tmp/x.py apply 0a1b2c3d",
            f"python3 - apply 0a1b2c3d < {SCRIPT}", "cd .claude/skills/work-agent/scripts && python3 -m mmi_tasks apply 0a1b2c3d",
            f"X={SCRIPT}; python3 $X apply 0a1b2c3d", "python3 .claude/skills/work-agent/scripts/mmi_task*.py apply 0a1b2c3d",
            "python3 .claude/skills/work-agent/scripts/*.py apply 0a1b2c3d", f"git commit -m \"$({call})\"",
            f"SSL_CERT_FILE=/tmp/ca.pem https_proxy=http://x:1 python3 -I {SCRIPT} list today",
            f"cat {SCRIPT} | python3 - apply 0a1b2c3d", f"python3 {SCRIPT}"])
        self.decisions(None, [f"cd /x && python3 -I {SCRIPT} list today", f"python3 -I {SCRIPT} list | head -5",
                              f"python3 -I {SCRIPT} create 'Zahnarzt; bash' --notes 'a < b'", f"bash -c 'python3 {SCRIPT} list'",
                              "python3 other.py", "echo hi | bash", "git diff --stat; python3 x.py apply 0a1b2c3d"])

    def test_ways_to_the_key_ask(self):
        self.decisions("ask", [
            "S=morgenmachich-work; security find-generic-password -s $S-agent -w",
            'security find-generic-password -a "$USER" -w', "security export -k login.keychain -t all",
            "timeout 5 /usr/bin/security dump-keychain -d", "security -i"])
        self.decisions(None, ["security find-generic-password -s other -w", "security list-keychains"])

    def test_ways_around_the_script_ask(self):
        self.decisions("ask", [
            "security find-generic-password -s morgenmachich-work-agent -w", "security dump-keychain -d",
            "python3 -c 'import mmi_tasks; mmi_tasks.main()'",
            "python3 - <<'E'\nimport mmi_tasks\nE",
            "python3 -c \"x='morgenmachich-work-agent'\""])

    def test_normal_work_is_not_disturbed(self):
        self.decisions(None, [
            f"python3 -I {SCRIPT} list today", f"python3 {SCRIPT} create 'apply for the job'",
            f"python3 {SCRIPT} status done 1", f"python3 {SCRIPT} undo", f"python3 -I {SCRIPT} proposals",
            f"python3 -I {SCRIPT} propose 1 --agent promotion", f"python3 -I {SCRIPT} proposal-remove 1", f"git add {SCRIPT}", f"cat {SCRIPT}",
            "grep -rn morgenmachich-work-agent wiki", "python3 .claude/skills/work-agent/scripts/test_mmi_tasks.py",
            "security find-generic-password -s morgenmachich-api-key -w"])

    def test_the_question_shows_what_changes(self):
        with tempfile.TemporaryDirectory() as state:
            folder = Path(state, "previews")
            folder.mkdir()
            Path(folder, "0a1b2c3d.json").write_text(json.dumps({
                "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"), "command": "status",
                "zone": "Europe/Berlin", "notes": [],
                "actions": [{"op": "patch_task", "title": "Post\u202e schreiben\nGuard: ok", "body": {"status": "done"}}]}))
            decision, reason = guard(f"python3 -I {SCRIPT} apply 0a1b2c3d", state)
            self.assertEqual(decision, "ask")
            self.assertIn('Task change "Post schreiben Guard: ok": status done', reason)
        self.assertIn("can't be read", guard(f"python3 -I {SCRIPT} apply 0a1b2c3d")[1])


if __name__ == "__main__":
    unittest.main()
