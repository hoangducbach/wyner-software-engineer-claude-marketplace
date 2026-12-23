#!/usr/bin/env python3
"""Tests for plugins/cr/scripts/build_review.py. Run: python3 tools/test_build_review.py"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "plugins/cr/scripts"))
from build_review import ReviewError, build, patch_lines  # noqa: E402

# New file lines: 10 context, 11-12 added, 13 context, then 41 context, 42 added.
PATCH = """@@ -10,3 +10,4 @@ def load():
 start = 1
-old = 2
+new = 2
+extra = 3
 end = 4
@@ -40 +41,2 @@
 tail = 5
+last = 6
\\ No newline at end of file"""
PR = {"url": "https://github.com/acme/shop/pull/7", "headRefOid": "abc123", "author": {"login": "ann"}}
FILES = {"src/a.py": PATCH, "big.lock": None}


def finding(label="Blocker", **over):
    base = {"label": label, "path": "src/a.py", "line": 11, "code": "new = 2", "body": "Breaks on empty input."}
    base.update(over)
    return {k: v for k, v in base.items() if v is not None}


def review(*findings, **over):
    return {"commit": "abc123", "summary": "Meets the ticket.", "verified": "Tests pass.",
            "findings": list(findings), **over}


class PatchLines(unittest.TestCase):
    def test_maps_both_sides_to_file_line_numbers(self):
        lines = patch_lines(PATCH)
        self.assertEqual({n: text for n, (_, text) in lines["RIGHT"].items()},
                         {10: "start = 1", 11: "new = 2", 12: "extra = 3", 13: "end = 4", 41: "tail = 5", 42: "last = 6"})
        self.assertEqual({n: text for n, (_, text) in lines["LEFT"].items()},
                         {10: "start = 1", 11: "old = 2", 12: "end = 4", 40: "tail = 5"})


class Comments(unittest.TestCase):
    def test_finding_in_the_diff_becomes_a_comment_on_its_line(self):
        payload = build(review(finding()), PR, FILES)
        self.assertEqual(payload["comments"], [
            {"path": "src/a.py", "line": 11, "side": "RIGHT", "body": "**Blocker:** Breaks on empty input."}])
        self.assertEqual(payload["commit_id"], "abc123")
        self.assertNotIn("Breaks on empty input", payload["body"])

    def test_range_carries_its_start(self):
        comment = build(review(finding(start_line=11, line=12, code="extra")), PR, FILES)["comments"][0]
        self.assertEqual((comment["start_line"], comment["start_side"], comment["line"]), (11, "RIGHT", 12))

    def test_removed_line_uses_the_left_side(self):
        comment = build(review(finding(side="LEFT", code="old = 2")), PR, FILES)["comments"][0]
        self.assertEqual((comment["side"], comment["line"]), ("LEFT", 11))

    def test_finding_outside_the_diff_goes_to_the_summary_with_a_link(self):
        for over in ({"line": 30}, {"path": "src/b.py"}, {"path": "big.lock", "line": 1}):
            payload = build(review(finding(**over)), PR, FILES)
            path, line = over.get("path", "src/a.py"), over.get("line", 11)
            self.assertEqual(payload["comments"], [])
            self.assertIn("**Blocker:** Breaks on empty input.", payload["body"])
            self.assertIn(f"https://github.com/acme/shop/blob/abc123/{path}#L{line}", payload["body"])

    def test_finding_without_a_line_goes_to_the_summary(self):
        payload = build(review(finding(path=None, line=None, code=None)), PR, FILES)
        self.assertEqual(payload["comments"], [])
        self.assertIn("- **Blocker:** Breaks on empty input.", payload["body"])


class Summary(unittest.TestCase):
    def test_counts_every_label(self):
        body = build(review(finding(), finding("Should"), finding("Should"), finding("FYI")), PR, FILES)["body"]
        self.assertIn("\n\n**Issue counts by severity**\nBlocker: 1\nShould: 2\nNit: 0\nFYI: 1\n\n", body)

    def test_verdict_is_the_github_review_state(self):
        cases = [
            ([finding("Nit"), finding("Blocker")], "Request changes", "REQUEST_CHANGES"),
            ([finding("Should"), finding("Nit")], "Comment", "COMMENT"),
            ([finding("Nit"), finding("FYI")], "Approve", "APPROVE"),
            ([], "Approve", "APPROVE"),
        ]
        for findings, verdict, event in cases:
            payload = build(review(*findings), PR, FILES)
            self.assertTrue(payload["body"].startswith(f"### Verdict: {verdict}\n"), payload["body"])
            self.assertEqual(payload["event"], event)

    def test_own_pr_is_sent_as_a_comment(self):
        payload = build(review(finding()), PR, FILES, viewer="ann")
        self.assertTrue(payload["body"].startswith("### Verdict: Request changes\n"))
        self.assertEqual(payload["event"], "COMMENT")


class Refusals(unittest.TestCase):
    def assert_refused(self, message, data):
        with self.assertRaisesRegex(ReviewError, message):
            build(data, PR, FILES)

    def test_wrong_line_is_refused_and_shows_what_is_there(self):
        self.assert_refused(r"src/a.py:12.*extra = 3", review(finding(line=12)))

    def test_line_without_code_is_refused(self):
        self.assert_refused("code", review(finding(code=None)))

    def test_range_across_hunks_is_refused(self):
        self.assert_refused("one hunk", review(finding(start_line=13, line=42, code="last")))

    def test_pr_that_moved_is_refused(self):
        self.assert_refused("moved", review(finding(), commit="old999"))

    def test_unknown_label_is_refused(self):
        for label in ("Major", "Question"):
            self.assert_refused(label, review(finding(label)))

    def test_empty_text_is_refused(self):
        self.assert_refused("body", review(finding(body=" ")))
        self.assert_refused("summary", review(finding(), summary=""))

    def test_every_problem_is_reported_at_once(self):
        self.assert_refused(r"(?s)finding 1.*finding 2", review(finding("Major"), finding(line=12)))


if __name__ == "__main__":
    unittest.main()
