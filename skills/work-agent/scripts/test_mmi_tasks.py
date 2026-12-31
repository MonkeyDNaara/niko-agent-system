#!/usr/bin/env python3
"""Tests of mmi_tasks.py without network and Keychain.
Run: python3 .claude/skills/work-agent/scripts/test_mmi_tasks.py"""
import copy
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import mmi_tasks as m  # noqa: E402

NOW = dt.datetime(2026, 12, 29, 12, 0, tzinfo=dt.timezone.utc)
BERLIN = ZoneInfo("Europe/Berlin")


class FakeApi(m.Api):
    """The server's behaviour as far as the script relies on it."""

    def __init__(self):
        self._zone = self._labels = None
        self.store = {"tasks": {}, "series": {}}
        self.label_rows = [{"id": str(uuid.uuid4()), "name": n} for n in ("Work", "Private")]
        self.writes, self.tick = [], 0

    def stamp(self):
        self.tick += 1
        return f"2026-12-29T12:00:00.{self.tick:03d}Z"

    def call(self, method, path, body=None):
        if method != "GET":
            self.writes.append((method, path, body))
        parts = path.strip("/").split("/")
        if path == "/settings":
            return {"timeZone": "Europe/Berlin"}
        if path == "/labels":
            return copy.deepcopy(self.label_rows)
        if path == "/labels/ensure":
            self.label_rows += [{"id": str(uuid.uuid4()), "name": n.replace("-", " ").capitalize()} for n in body["names"]]
            return {}
        rows = self.store[parts[0]]
        if len(parts) == 1 and method == "GET":
            return copy.deepcopy(list(rows.values()))
        if len(parts) == 1:
            base = {"status": "open", "seriesId": None, "sortOrder": None, "priority": "none", "labelIds": []}
            if parts[0] == "series":
                base = {"active": True, "priority": "none", "labelIds": [], "subtaskTemplate": []}
            row = {**base, **body, "id": str(uuid.uuid4()), "createdAt": self.stamp(), "updatedAt": self.stamp()}
            rows[row["id"]] = row
            return copy.deepcopy(row)
        if parts[1] not in rows:
            raise m.Problem("There is no such task or series (404).")
        if parts[-1] == "occurrences":
            return {"upcoming": 9, "total": 12}
        if method == "PATCH":
            rows[parts[1]].update(copy.deepcopy(body), updatedAt=self.stamp())
        return copy.deepcopy(rows[parts[1]])


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patch = mock.patch.dict(os.environ, {"MMI_STATE_DIR": folder.name})
        patch.start()
        self.addCleanup(patch.stop)
        self.state, self.api = Path(folder.name), FakeApi()

    def run_cmd(self, *argv):
        try:
            args = m.build_parser().parse_args(argv)
            return args.run(self.api, args, NOW)
        except m.Problem as problem:
            return problem.answer

    def task(self, title="A", *more):
        return self.run_cmd("create", title, *more)["task"]["id"]

    def field(self, task_id, key):
        return self.api.store["tasks"][task_id][key]


class Tasks(Base):
    def test_create_reports_date_and_labels(self):
        task = self.run_cmd("create", "Post", "--due", "2026-12-30", "--label", "work", "--label", "post")["task"]
        self.assertEqual((task["due"], task["labels"], task["agent"]), ("2026-12-30 (Wed)", ["Work", "Post"], "promotion"))
        self.assertEqual(self.field(task["id"], "dueDate"), "2026-12-29T23:00:00.000Z")

    def test_only_agent_labels_are_created(self):
        answer = self.run_cmd("create", "A", "--label", "Wrok")
        self.assertFalse(answer["ok"])
        self.assertEqual(self.api.writes, [])

    def test_duplicate_is_not_created(self):
        self.task("Call  mum", "--due", "today")
        writes = len(self.api.writes)
        answer = self.run_cmd("create", "call Mum", "--due", "2026-12-29T18:00")
        self.assertFalse(answer["ok"])
        self.assertEqual(len(answer["existing"]), 1)
        self.assertEqual(len(self.api.writes), writes)
        self.assertTrue(self.run_cmd("create", "call Mum", "--due", "tomorrow")["ok"])

    def test_telegram_can_only_create_so_many_per_hour(self):
        with mock.patch.dict(os.environ, {"MMI_CREATE_LIMIT": "2"}):
            self.task("A"), self.task("B")
            writes = len(self.api.writes)
            self.assertIn("Limit", self.run_cmd("create", "C")["error"])
            self.assertEqual(len(self.api.writes), writes)
            path = self.state / "journal.jsonl"
            old = m.to_iso(dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=61))
            path.write_text("".join(json.dumps({**json.loads(line), "at": old}) + "\n" for line in path.read_text().splitlines()))
            self.assertTrue(self.run_cmd("create", "C")["ok"])
        with mock.patch.dict(os.environ, {"MMI_CREATE_LIMIT": "x"}):
            self.assertFalse(self.run_cmd("create", "D")["ok"])
        self.assertTrue(self.run_cmd("create", "D")["ok"])

    def test_list_hides_notes_and_sorts_by_day(self):
        self.task("late", "--due", "2026-12-28", "--notes", "secret text")
        self.task("now", "--due", "today")
        self.task("next", "--due", "tomorrow")
        self.task("some day")
        answer = self.run_cmd("list")
        self.assertEqual([t["title"] for t in answer["tasks"]], ["late", "now"])
        self.assertTrue(answer["tasks"][0]["overdue"] and answer["tasks"][0]["hasNotes"])
        self.assertNotIn("overdue", answer["tasks"][1])
        self.assertNotIn("secret text", json.dumps(answer))
        self.assertEqual(self.run_cmd("show", answer["tasks"][0]["id"])["task"]["notes"], "secret text")

    def test_update_up_to_three_directly_more_only_as_preview(self):
        ids = [self.task(t) for t in "abcd"]
        self.assertTrue(self.run_cmd("update", *ids[:3], "--priority", "high")["changed"])
        writes = len(self.api.writes)
        answer = self.run_cmd("update", *ids, "--due", "2027-01-02")
        self.assertFalse(answer["changed"])
        self.assertEqual((len(self.api.writes), len(answer["summary"])), (writes, 4))
        self.assertTrue(self.run_cmd("apply", answer["preview"])["changed"])
        self.assertEqual(self.field(ids[3], "dueDate"), "2027-01-01T23:00:00.000Z")

    def test_done_is_only_a_preview(self):
        task_id = self.task()
        writes = len(self.api.writes)
        answer = self.run_cmd("status", "done", task_id)
        self.assertEqual((self.field(task_id, "status"), len(self.api.writes)), ("open", writes))
        self.run_cmd("apply", answer["preview"])
        self.assertEqual(self.field(task_id, "status"), "done")
        self.assertFalse(self.run_cmd("update", task_id, "--status", "open")["ok"])

    def test_preview_runs_once_not_late_and_not_on_changed_tasks(self):
        first, second = self.task("a"), self.task("b")
        used = self.run_cmd("status", "done", first)["preview"]
        self.assertTrue(self.run_cmd("apply", used)["ok"])
        self.assertFalse(self.run_cmd("apply", used)["ok"])
        stale = self.run_cmd("status", "done", second)["preview"]
        self.run_cmd("update", second, "--priority", "low")
        answer = self.run_cmd("apply", stale)
        self.assertEqual((answer["ok"], answer["changed"], self.field(second, "status")), (False, False, "open"))
        late = self.run_cmd("status", "done", second)["preview"]
        path = m.preview_path(late)
        path.write_text(json.dumps({**json.loads(path.read_text()), "at": "2020-01-01T00:00:00.000Z"}))
        self.assertIn("older", self.run_cmd("apply", late)["error"])
        self.assertFalse(self.run_cmd("apply", "../../../x")["ok"])

    def test_stops_at_a_problem_and_says_what_is_done(self):
        ids = [self.task(t) for t in "abcd"]
        preview = self.run_cmd("update", *ids, "--priority", "high")["preview"]
        self.run_cmd("update", ids[1], "--priority", "low")
        answer = self.run_cmd("apply", preview)
        self.assertEqual(([d["title"] for d in answer["done"]], answer["notDone"]), (["a"], ["b", "c", "d"]))

    def test_undo_brings_back_the_old_values(self):
        task_id = self.task("A", "--due", "today", "--notes", "old")
        self.run_cmd("update", task_id, "--due", "none", "--append-notes", "new", "--add-label", "Work")
        self.assertEqual(self.field(task_id, "notes"), "old\n\nnew")
        answer = self.run_cmd("undo")
        self.assertFalse(answer["changed"])
        self.run_cmd("apply", answer["preview"])
        self.assertEqual([self.field(task_id, k) for k in ("dueDate", "allDay", "notes", "labelIds")],
                         ["2026-12-28T23:00:00.000Z", True, "old", []])

    def test_undo_keeps_what_niko_changed_later(self):
        task_id = self.task()
        self.run_cmd("update", task_id, "--priority", "high", "--title", "B")
        self.api.store["tasks"][task_id]["title"] = "Niko's title"
        self.run_cmd("apply", self.run_cmd("undo")["preview"])
        self.assertEqual((self.field(task_id, "title"), self.field(task_id, "priority")), ("Niko's title", "none"))

    def test_undo_of_create_says_that_a_key_cannot_delete(self):
        self.task()
        self.assertIn("Delete it in the app", self.run_cmd("undo")["fix"])

    def test_journal_forgets_after_thirty_days(self):
        self.task("old")
        path = self.state / "journal.jsonl"
        entry = json.loads(path.read_text())
        ages = [dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=d) for d in (31, 29)]
        path.write_text("".join(json.dumps({**entry, "id": str(i), "at": m.to_iso(a)}) + "\n" for i, a in enumerate(ages)))
        self.task("new")
        self.assertEqual([e["id"] for e in m.read_journal()][:-1], ["1"])
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(list(self.state.glob("*.tmp")), [])

    def test_state_is_private(self):
        self.run_cmd("status", "done", self.task())
        files = [p for p in self.state.rglob("*") if p.suffix in (".json", ".jsonl")]
        self.assertEqual({p.stat().st_mode & 0o777 for p in files}, {0o600})
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700)


class Proposals(Base):
    """Open "proposal: done" of the agents (manager-agent-v1, decision 1.3)."""

    def titles(self):
        return [p["title"] for p in self.run_cmd("proposals")["proposals"]]

    def test_a_proposal_leaves_the_task_open_and_stays(self):
        task = self.task("Post")
        writes = len(self.api.writes)
        self.assertTrue(self.run_cmd("propose", task, "--agent", "promotion")["ok"])
        for _ in range(2):
            self.assertEqual(self.run_cmd("proposals")["proposals"], [
                {"id": task, "title": "Post", "agent": "promotion", "since": "2026-12-29 (Tue)"}])
        self.assertEqual((self.field(task, "status"), len(self.api.writes)), ("open", writes))

    def test_only_id_agent_and_date_are_stored_privately(self):
        task = self.task("Very private title", "--notes", "secret text")
        self.run_cmd("propose", task, "--agent", "planner")
        path = self.state / "proposals.json"
        self.assertEqual(json.loads(path.read_text()), {task: {"agent": "planner", "date": "2026-12-29"}})
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_twice_is_one_proposal(self):
        task = self.task("Post")
        self.run_cmd("propose", task, "--agent", "planner")
        self.run_cmd("propose", task, "--agent", "promotion")
        self.assertEqual([p["agent"] for p in self.run_cmd("proposals")["proposals"]], ["promotion"])

    def test_done_skipped_or_deleted_tasks_disappear(self):
        ids = [self.task(t) for t in ("done", "skipped", "deleted", "open")]
        for i in ids:
            self.run_cmd("propose", i, "--agent", "test")
        self.api.store["tasks"][ids[0]]["status"] = "done"
        self.api.store["tasks"][ids[1]]["status"] = "skipped"
        del self.api.store["tasks"][ids[2]]
        self.assertEqual(self.titles(), ["open"])
        self.assertEqual(list(json.loads((self.state / "proposals.json").read_text())), [ids[3]])

    def test_the_title_is_the_current_one(self):
        task = self.task("Old")
        self.run_cmd("propose", task, "--agent", "test")
        self.run_cmd("update", task, "--title", "New")
        self.assertEqual(self.titles(), ["New"])

    def test_remove_changes_only_the_list(self):
        task = self.task("Post")
        self.run_cmd("propose", task, "--agent", "promotion")
        writes = len(self.api.writes)
        self.assertTrue(self.run_cmd("proposal-remove", task)["changed"])
        self.assertEqual((self.titles(), self.field(task, "status"), len(self.api.writes)), ([], "open", writes))
        self.assertFalse(self.run_cmd("proposal-remove", task)["ok"])

    def test_only_open_tasks_and_known_agents(self):
        task = self.task("Post")
        self.assertFalse(self.run_cmd("propose", task, "--agent", "start now")["ok"])
        self.assertFalse(self.run_cmd("propose", task)["ok"])
        self.assertFalse(self.run_cmd("propose", str(uuid.uuid4()), "--agent", "test")["ok"])
        self.api.store["tasks"][task]["status"] = "done"
        self.assertFalse(self.run_cmd("propose", task, "--agent", "test")["ok"])
        self.assertEqual(self.titles(), [])

    def test_a_damaged_list_is_reported_and_kept(self):
        task, path = self.task("Post"), self.state / "proposals.json"
        for text in ("{broken", "[]", '{"a": 1}', '{"a": {"agent": "test"}}', '{"a": {"agent": "test", "date": "x"}}'):
            path.write_text(text)
            for command in (["proposals"], ["propose", task, "--agent", "test"], ["proposal-remove", task]):
                self.assertIn("damaged", self.run_cmd(*command)["error"], text)
            self.assertEqual(path.read_text(), text)

    def test_nothing_is_lost_when_the_app_is_not_reachable(self):
        task = self.task("Post")
        self.run_cmd("propose", task, "--agent", "promotion")
        with mock.patch.object(self.api, "call", side_effect=m.Problem("MorgenMachIch is not reachable.")):
            self.assertFalse(self.run_cmd("proposals")["ok"])
        self.assertEqual(self.titles(), ["Post"])


class Series(Base):
    def test_create_is_a_preview_with_rule_start_and_count(self):
        answer = self.run_cmd("series-create", "Sport", "--every", "weekly", "--days", "tue,thu", "--start", "2026-12-29")
        self.assertEqual(self.api.writes, [])
        self.assertIn("every week on tue, thu", answer["summary"][0])
        self.assertIn("start 2026-12-29 (Tue)", answer["summary"][0])
        self.assertIn("60 days: 18. First: 2026-12-29 (Tue), 2026-12-31 (Thu)", answer["summary"][1])
        self.run_cmd("apply", answer["preview"])
        self.assertEqual(len(self.api.store["series"]), 1)
        self.assertFalse(self.run_cmd("series-create", "sport", "--every", "daily", "--start", "today")["ok"])

    def test_change_and_pause_are_previews(self):
        self.run_cmd("apply", self.run_cmd("series-create", "S", "--every", "daily", "--start", "today")["preview"])
        series_id = next(iter(self.api.store["series"]))
        change = self.run_cmd("series-update", series_id, "--interval", "2")
        self.assertIn("overwrites: 9", " ".join(change["summary"]))
        pause = self.run_cmd("series-pause", series_id)
        self.assertEqual(pause["summary"], ['Series change "S": pause'])
        self.assertTrue(self.api.store["series"][series_id]["active"])
        self.run_cmd("apply", pause["preview"])
        self.assertEqual(self.api.writes[-1][2], {"active": False})

    def test_rules_that_do_not_fit(self):
        for extra in (["--every", "weekly"], ["--every", "monthly"], ["--every", "daily", "--days", "mon"], [],
                      ["--every", "weekly", "--days", "foo"], ["--every", "monthly", "--nth", "5-mon"]):
            with self.subTest(extra=extra):
                self.assertFalse(self.run_cmd("series-create", "S", "--start", "today", *extra)["ok"])


class Target(unittest.TestCase):
    KEY = "mmi_" + "a" * 43

    def target(self, **env):
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(m.subprocess, "run") as run:
            run.return_value.stdout = self.KEY + "\n"
            return m.read_target(), run.called

    def test_the_real_key_only_goes_to_the_live_app(self):
        self.assertEqual(self.target(), ((m.LIVE_URL, self.KEY), True))
        for url in ("https://evil.example", "http://morgenmachich.de", "https://morgenmachich.de.evil.example",
                    "https://morgenmachich.de@evil.example", "https://u@localhost"):
            with self.subTest(url=url), self.assertRaises(m.Problem):
                self.target(MORGENMACHICH_URL=url)

    def test_own_certificates_and_proxies_are_not_used(self):
        for name in ("SSL_CERT_FILE", "SSL_CERT_DIR"):
            with self.subTest(name=name), self.assertRaises(m.Problem):
                self.target(**{name: "/tmp/x"})
        with mock.patch.dict(os.environ, {"https_proxy": "http://evil.example:1", "http_proxy": "http://evil.example:1"}), \
                mock.patch.object(m, "read_target", return_value=(m.LIVE_URL, self.KEY)):
            handlers = m.Api().opener.handlers
        self.assertFalse([h for h in handlers if getattr(h, "proxies", None)])

    def test_apply_only_in_the_vault(self):
        m.require_vault(m.VAULT / "wiki")
        self.assertTrue((m.VAULT / "README.md").exists())
        for folder in ("/tmp", m.VAULT.parent, f"{m.VAULT}-copy"):
            with self.subTest(folder=folder), self.assertRaises(m.Problem):
                m.require_vault(folder)

    def test_a_local_test_never_reads_the_keychain(self):
        test_key = "mmi_" + "b" * 43
        self.assertEqual(self.target(MORGENMACHICH_URL="http://localhost:3000", MMI_TEST_KEY=test_key),
                         (("http://localhost:3000", test_key), False))
        with self.assertRaises(m.Problem):
            self.target(MORGENMACHICH_URL="http://localhost:3000")

    def test_messages_never_contain_the_key(self):
        with self.assertRaises(m.Problem) as caught:
            self.target(MORGENMACHICH_URL="http://localhost", MMI_TEST_KEY="mmi_wrong-secret")
        self.assertNotIn("wrong-secret", json.dumps(caught.exception.answer))


class Limits(unittest.TestCase):
    def call(self, *answers, method="POST"):
        with mock.patch.object(m, "read_target", return_value=("http://localhost", "k")):
            api = m.Api()
        api.opener = mock.Mock()
        api.opener.open.side_effect = answers
        with mock.patch.object(m.time, "sleep") as sleep:
            try:
                return api.call(method, "/tasks", {}), sleep.mock_calls
            except m.Problem as problem:
                return str(problem), sleep.mock_calls

    @staticmethod
    def refused(code, wait):
        return m.urllib.error.HTTPError("u", code, "x", {"Retry-After": wait} if wait else {}, io.BytesIO(b"{}"))

    def test_rate_limit_waits_once(self):
        saved = mock.MagicMock()
        saved.__enter__.return_value.read.return_value = b'{"data": 1}'
        self.assertEqual(self.call(self.refused(429, "5"), saved), (1, [mock.call(6)]))
        self.assertIn("429", self.call(self.refused(429, "5"), self.refused(429, "5"))[0])
        self.assertEqual(self.call(self.refused(429, "600"))[1], [])

    def test_a_broken_write_is_never_repeated(self):
        for error in (TimeoutError(), m.urllib.error.URLError("x")):
            answer, sleeps = self.call(error)
            self.assertIn("unclear", answer)
            self.assertEqual(sleeps, [])
        self.assertIn("500", self.call(self.refused(500, "5"))[0])


class Dates(unittest.TestCase):
    def test_summer_and_winter_time(self):
        self.assertEqual(m.parse_due("2026-07-01T09:00", BERLIN, NOW), ("2026-07-01T07:00:00.000Z", False))
        self.assertEqual(m.parse_due("2026-12-01T09:00", BERLIN, NOW), ("2026-12-01T08:00:00.000Z", False))

    def test_today_is_the_day_in_the_saved_time_zone(self):
        late = dt.datetime(2026, 12, 29, 23, 30, tzinfo=dt.timezone.utc)
        self.assertEqual(m.parse_due("today", BERLIN, late), ("2026-12-29T23:00:00.000Z", True))

    def test_invalid(self):
        for text in ("30.12.2026", "2026-02-30", "morgen", ""):
            with self.subTest(text=text), self.assertRaises(m.Problem):
                m.parse_due(text, BERLIN, NOW)

    def test_answers_have_no_invisible_characters(self):
        hidden = "a\u200b\U000e0041\U000e0101\ufe01b\nc ❤\ufe0f"
        self.assertEqual(m.visible({"tasks": [{"notes": hidden, "n": 1, "x": None}]}),
                         {"tasks": [{"notes": "ab\nc ❤\ufe0f", "n": 1, "x": None}]})

    def test_clean_removes_line_breaks_and_invisible_characters(self):
        self.assertEqual(m.clean("a\u202eb\u200b\nc\x1b[31m"), "ab c[31m")


if __name__ == "__main__":
    unittest.main()
