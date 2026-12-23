#!/usr/bin/env python3
"""Turn review findings into one GitHub review whose comments sit on the right file and line.

Reads the findings (JSON), checks every line against the PR's diff, and writes the payload for
`POST /repos/{owner}/{repo}/pulls/{n}/reviews`. It never posts: it prints a preview and the `gh`
command that would. GitHub rejects the whole review when one comment is off the diff, so a finding
that cannot sit on a changed hunk goes into the summary with a link instead.

The verdict is the GitHub review state: any Blocker → Request changes, any Should → Comment,
otherwise Approve. GitHub takes only Comment on your own PR, so there the review is sent as one.

Usage: build_review.py <pr number or url> <findings.json>
Exit: 0 payload written next to the findings, 1 findings refused, 2 gh or usage error.

findings.json:
  {"commit": "<PR head SHA that was reviewed>",
   "summary": "<two sentences at most>",
   "verified": "<what ran, what could not be checked>",
   "findings": [{"label": "Blocker|Should|Nit|FYI", "body": "<text>",
                 "path": "src/a.py", "line": 42, "code": "<text on that line>",
                 "start_line": 40,       optional, first line of a range
                 "side": "LEFT"}]}       optional, for a removed line (old file's number)
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

LABELS = ("Blocker", "Should", "Nit", "FYI")
EVENTS = {"Request changes": "REQUEST_CHANGES", "Comment": "COMMENT", "Approve": "APPROVE"}
HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")


class ReviewError(Exception):
    """The findings cannot be turned into a review as written."""


def patch_lines(patch: str | None) -> dict[str, dict[int, tuple[int, str]]]:
    """Per side, the line numbers GitHub accepts a comment on → (hunk index, text)."""
    sides: dict[str, dict[int, tuple[int, str]]] = {"LEFT": {}, "RIGHT": {}}
    hunk = old = new = 0
    for row in (patch or "").split("\n"):
        header = HUNK.match(row)
        if header:
            hunk, old, new = hunk + 1, int(header.group(1)), int(header.group(2))
            continue
        mark, text = row[:1], row[1:]
        if mark in (" ", "-"):
            sides["LEFT"][old] = (hunk, text)
            old += 1
        if mark in (" ", "+"):
            sides["RIGHT"][new] = (hunk, text)
            new += 1
    return sides


def verdict(findings: list[dict]) -> str:
    labels = {f["label"] for f in findings}
    if "Blocker" in labels:
        return "Request changes"
    return "Comment" if "Should" in labels else "Approve"


def inline_comment(finding: dict, files: dict[str, str | None]) -> dict | None:
    """The comment for a finding on the diff, or None when its line is not part of the diff."""
    path, line, side = finding.get("path"), finding.get("line"), finding.get("side", "RIGHT")
    if side not in ("LEFT", "RIGHT"):
        raise ReviewError(f"side must be LEFT or RIGHT, not {side!r}")
    lines = patch_lines(files.get(path))[side]
    if line not in lines:
        return None
    hunk, text = lines[line]
    code = (finding.get("code") or "").strip()
    if not code or code not in text:
        raise ReviewError(f"`code` must quote {path}:{line}, which reads: {text.strip()!r}")
    comment = {"path": path, "line": line, "side": side, "body": f"**{finding['label']}:** {finding['body'].strip()}"}
    start = finding.get("start_line")
    if start is not None and start != line:
        if start > line or lines.get(start, (None,))[0] != hunk:
            raise ReviewError(f"{path}:{start}-{line} must stay inside one hunk, first line first")
        comment.update(start_line=start, start_side=side)
    return comment


def summary_item(finding: dict, blob_url: str) -> str:
    text = f"- **{finding['label']}:** {finding['body'].strip()}"
    path, line = finding.get("path"), finding.get("line")
    if not path:
        return text
    anchor, place = (f"#L{line}", f"{path}:{line}") if line else ("", path)
    return f"{text} [`{place}`]({blob_url}/{quote(path)}{anchor})"


def build(review: dict, pr: dict, files: dict[str, str | None], viewer: str = "") -> dict:
    """The review payload, sent by `viewer` (a GitHub login). Raises ReviewError listing every problem found."""
    head = pr["headRefOid"]
    problems = [f"`{key}` is empty" for key in ("summary", "verified") if not (review.get(key) or "").strip()]
    if review.get("commit") != head:
        problems.append(f"the PR moved: reviewed {review.get('commit')}, head is {head}. Review the new commits first")

    comments, elsewhere = [], []
    findings = review.get("findings", [])
    for number, finding in enumerate(findings, 1):
        try:
            if finding.get("label") not in LABELS:
                raise ReviewError(f"label {finding.get('label')!r} is not one of {', '.join(LABELS)}")
            if not (finding.get("body") or "").strip():
                raise ReviewError("`body` is empty")
            comment = inline_comment(finding, files)
            if comment:
                comments.append(comment)
            else:
                elsewhere.append(finding)
        except ReviewError as error:
            problems.append(f"finding {number}: {error}")
    if problems:
        raise ReviewError("\n".join(problems))

    state = verdict(findings)
    event = "COMMENT" if viewer == pr["author"]["login"] else EVENTS[state]
    counts = "\n".join(f"{label}: {sum(f['label'] == label for f in findings)}" for label in LABELS)
    parts = [f"### Verdict: {state}", f"**Issue counts by severity**\n{counts}", review["summary"].strip(),
             f"**Verified:** {review['verified'].strip()}"]
    if elsewhere:
        blob_url = pr["url"].split("/pull/")[0] + f"/blob/{head}"
        parts.append("**Outside the diff**\n" + "\n".join(summary_item(f, blob_url) for f in elsewhere))
    return {"commit_id": head, "event": event, "body": "\n\n".join(parts), "comments": comments}


def gh(*args: str) -> str:
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])}: {result.stderr.strip()}")
    return result.stdout


def preview(payload: dict, files: dict[str, str | None]) -> str:
    blocks = [payload["body"]]
    for c in payload["comments"]:
        span = f"{c['start_line']}-{c['line']}" if "start_line" in c else str(c["line"])
        code = patch_lines(files[c["path"]])[c["side"]][c["line"]][1].strip()
        blocks.append(f"{c['path']}:{span}{' (removed)' if c['side'] == 'LEFT' else ''}\n  > {code}\n  {c['body']}")
    return "\n\n".join(blocks)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build one GitHub review from findings. Never posts.")
    parser.add_argument("pr")
    parser.add_argument("findings", type=Path)
    args = parser.parse_args()
    try:
        review = json.loads(args.findings.read_text(encoding="utf-8"))
        pr = json.loads(gh("pr", "view", args.pr, "--json", "url,headRefOid,author"))
        viewer = gh("api", "user", "--jq", ".login").strip()
        owner_repo, number = re.search(r"([^/]+/[^/]+)/pull/(\d+)$", pr["url"]).groups()
        endpoint = f"repos/{owner_repo}/pulls/{number}"
        rows = gh("api", "--paginate", f"{endpoint}/files?per_page=100", "--jq", ".[] | {filename, patch}")
        files = {row["filename"]: row["patch"] for row in map(json.loads, rows.splitlines())}
    except (OSError, ValueError, RuntimeError) as error:
        print(f"build_review: {error}", file=sys.stderr)
        return 2
    try:
        payload = build(review, pr, files, viewer)
    except ReviewError as error:
        print(f"Refused:\n{error}", file=sys.stderr)
        return 1
    out = args.findings.with_name("review-payload.json")
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(preview(payload, files))
    print(f"\n{len(payload['comments'])} inline comment(s), sent as {payload['event']}. Nothing was posted. To post:\n"
          f"gh api --method POST {endpoint}/reviews --input {shlex.quote(str(out))} --jq .html_url")
    return 0


if __name__ == "__main__":
    sys.exit(main())
