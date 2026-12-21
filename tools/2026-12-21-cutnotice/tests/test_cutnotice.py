import json
import os
import subprocess
import sys
import tempfile
import unittest

from cutnotice.checks import audit, check_hop, check_result
from cutnotice.cli import main
from cutnotice.model import Hop, Result, Transcript, load, load_path


def _res(**kw):
    base = dict(id="r", tool="exec", truncated=True)
    base.update(kw)
    return Result(**base)


def _tr(results, hops=None, tools=None):
    return Transcript(agent_tools=tools or [], results=results, hops=hops or [])


class ModelTests(unittest.TestCase):
    def test_load_minimal(self):
        t = load({"events": []})
        self.assertEqual(t.results, [])
        self.assertEqual(t.hops, [])

    def test_load_splits_results_and_hops(self):
        t = load({
            "agent_tools": ["read"],
            "events": [
                {"kind": "tool_result", "id": "r1", "tool": "exec", "truncated": True},
                {"kind": "summary", "id": "h1", "text": "done", "refs": ["r1"]},
            ],
        })
        self.assertEqual(len(t.results), 1)
        self.assertEqual(len(t.hops), 1)
        self.assertEqual(t.agent_tools, ["read"])
        self.assertEqual(t.hops[0].refs, ["r1"])

    def test_default_kind_is_tool_result(self):
        t = load({"events": [{"id": "r1"}]})
        self.assertEqual(len(t.results), 1)

    def test_missing_fields_are_unknown_not_guessed(self):
        r = load({"events": [{"id": "r1", "truncated": True}]}).results[0]
        self.assertIsNone(r.full_lines)
        self.assertIsNone(r.shown_lines)
        self.assertEqual(r.kept, "unknown")
        self.assertTrue(r.narrowable)

    def test_as_int_ignores_bool_and_junk(self):
        t = load({"events": [{
            "id": "r1", "truncated": True,
            "full_lines": True, "shown_lines": "12", "claimed_missing_lines": "abc",
        }]})
        r = t.results[0]
        self.assertIsNone(r.full_lines)   # bool is not a count
        self.assertEqual(r.shown_lines, 12)
        self.assertIsNone(r.claimed_missing_lines)

    def test_load_rejects_non_object_root(self):
        with self.assertRaises(ValueError):
            load([])

    def test_load_rejects_missing_events(self):
        with self.assertRaises(ValueError):
            load({"agent_tools": []})

    def test_load_path(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"events": []}, fh)
            self.assertEqual(len(load_path(path).results), 0)
        finally:
            os.unlink(path)


class CheckResultTests(unittest.TestCase):
    def test_not_truncated_is_clean(self):
        self.assertEqual(check_result(_res(truncated=False), []), [])

    def test_countless(self):
        f = check_result(_res(notice="truncated"), [])
        self.assertEqual([x.kind for x in f], ["countless"])
        self.assertEqual(f[0].severity, "high")

    def test_notice_with_number_has_no_countless(self):
        f = check_result(_res(notice="showing 50 of 312", kept="head+tail"), [])
        self.assertNotIn("countless", [x.kind for x in f])

    def test_count_wrong_escaped_newline_hint(self):
        f = check_result(_res(
            notice="1 lines output", full_lines=2000, shown_lines=50,
            claimed_missing_lines=1,
        ), [])
        kinds = [x.kind for x in f]
        self.assertIn("count-wrong", kinds)
        cw = [x for x in f if x.kind == "count-wrong"][0]
        self.assertIn("escaped-\\n", cw.detail)
        self.assertTrue(any("hermes" in r for r in cw.refs))

    def test_count_right_no_finding(self):
        f = check_result(_res(
            notice="showing 50 of 312", full_lines=312, shown_lines=50,
            claimed_missing_lines=262, kept="head+tail",
        ), [])
        self.assertNotIn("count-wrong", [x.kind for x in f])

    def test_tail_lost(self):
        f = check_result(_res(notice="showing 50 of 312", kept="head"), [])
        self.assertIn("tail-lost", [x.kind for x in f])

    def test_head_plus_tail_no_tail_lost(self):
        f = check_result(_res(notice="showing 50 of 312", kept="head+tail"), [])
        self.assertNotIn("tail-lost", [x.kind for x in f])

    def test_dead_path_no_reader(self):
        f = check_result(_res(
            notice="showing 50 of 312", kept="head+tail",
            recovery_path="file:///out.txt",
        ), ["grep", "bash"])
        self.assertIn("dead-path", [x.kind for x in f])

    def test_dead_path_with_reader_is_clean(self):
        f = check_result(_res(
            notice="showing 50 of 312", kept="head+tail",
            recovery_path="file:///out.txt",
        ), ["read", "grep"])
        self.assertNotIn("dead-path", [x.kind for x in f])

    def test_rerun_dead(self):
        f = check_result(_res(
            notice="showing 50 of 312", kept="head+tail",
            advises_rerun=True, narrowable=False,
        ), [])
        self.assertIn("rerun-dead", [x.kind for x in f])

    def test_rerun_actionable_when_narrowable(self):
        f = check_result(_res(
            notice="showing 50 of 312", kept="head+tail",
            advises_rerun=True, narrowable=True,
        ), [])
        self.assertNotIn("rerun-dead", [x.kind for x in f])


class CheckHopTests(unittest.TestCase):
    def test_hop_without_cut_ref_is_clean(self):
        t = _tr([_res(id="r1")])
        h = Hop(id="h1", kind="summary", text="all done", refs=["other"])
        self.assertEqual(check_hop(h, t), [])

    def test_hop_carrying_marker_is_clean(self):
        t = _tr([_res(id="r1")])
        h = Hop(id="h1", kind="summary", text="partial output, showing 50 of 312", refs=["r1"])
        self.assertEqual(check_hop(h, t), [])

    def test_hop_drops_single_notice_medium(self):
        t = _tr([_res(id="r1")])
        h = Hop(id="h1", kind="summary", text="the log had 50 errors", refs=["r1"])
        f = check_hop(h, t)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].kind, "notice-dropped")
        self.assertEqual(f[0].severity, "medium")

    def test_hop_merges_two_cuts_high(self):
        t = _tr([_res(id="r1"), _res(id="r2")])
        h = Hop(id="h1", kind="handoff", text="combined results", refs=["r1", "r2"])
        f = check_hop(h, t)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].kind, "notice-dropped")
        self.assertEqual(f[0].severity, "high")
        self.assertIn("2 truncated", f[0].detail)


class AuditTests(unittest.TestCase):
    def test_clean_transcript(self):
        t = _tr([_res(notice="showing 50 of 312", kept="head+tail")],
                [Hop(id="h1", kind="final", text="partial: 50 of 312", refs=["r"])],
                ["read"])
        self.assertEqual(audit(t), [])

    def test_sorted_by_severity(self):
        t = _tr([
            _res(id="r1", notice="showing 50 of 312", kept="head+tail",
                 advises_rerun=True, narrowable=False),  # medium
            _res(id="r2", notice="truncated", kept="head"),  # high x2
        ])
        f = audit(t)
        sevs = [x.severity for x in f]
        self.assertEqual(sevs, sorted(sevs, key=lambda s: {"high": 0, "medium": 1, "low": 2}[s]))


class CliTests(unittest.TestCase):
    def test_demo_returns_findings(self):
        self.assertEqual(main(["demo"]), 1)

    def test_demo_json(self):
        fd, path = tempfile.mkstemp()
        os.close(fd)
        old = sys.stdout
        try:
            with open(path, "w", encoding="utf-8") as fh:
                sys.stdout = fh
                rc = main(["demo", "--json"])
        finally:
            sys.stdout = old
        self.assertEqual(rc, 1)
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertGreater(data["count"], 0)
        os.unlink(path)

    def test_check_clean_file_exit_zero(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"events": []}, fh)
        try:
            self.assertEqual(main(["check", path]), 0)
        finally:
            os.unlink(path)

    def test_check_bad_file_exit_two(self):
        self.assertEqual(main(["check", "/no/such/file.json"]), 2)

    def test_no_args_exit_two(self):
        self.assertEqual(main([]), 2)

    def test_unknown_command_exit_two(self):
        self.assertEqual(main(["frobnicate"]), 2)

    def test_module_invocation(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out = subprocess.run(
            [sys.executable, "-m", "cutnotice", "demo"],
            cwd=root, capture_output=True, text=True,
        )
        self.assertEqual(out.returncode, 1)
        self.assertIn("countless", out.stdout)


if __name__ == "__main__":
    unittest.main()
