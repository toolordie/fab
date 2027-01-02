#!/usr/bin/env python3
"""Open, update, or auto-close a single rolling GitHub Issue for MCPs offline >= 7 days."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import poll  # noqa: E402

ISSUE_TITLE = "Stale / offline MCP endpoints (7+ days)"


def _run_gh(args: list[str], stdin_text: str | None = None) -> str:
    proc = subprocess.run(
        ["gh", *args],
        input=stdin_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return proc.stdout


def find_open_stale_issue(title: str) -> dict[str, Any] | None:
    out = _run_gh(
        [
            "issue",
            "list",
            "--state",
            "open",
            "--limit",
            "100",
            "--json",
            "number,title,body",
        ]
    )
    issues = json.loads(out) if out.strip() else []
    for issue in issues:
        if issue.get("title") == title:
            return issue
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync rolling GitHub Issue for stale offline MCP shops.")
    parser.add_argument("--status", type=Path, default=poll.DEFAULT_STATUS)
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--title", default=ISSUE_TITLE)
    parser.add_argument("--dry-run", action="store_true", help="Print action without calling gh CLI")
    args = parser.parse_args()

    status_doc = poll.load_json_or_default(args.status, {})
    stale = poll.find_stale_offline_shops(status_doc, stale_days=args.days)

    if args.dry_run:
        if stale:
            print(f"[DRY-RUN] {len(stale)} stale shop(s) (>= {args.days}d offline):")
            print(poll.render_stale_issue_body(stale, stale_days=args.days))
        else:
            print(f"[DRY-RUN] No MCP endpoints offline >= {args.days} days.")
        return 0

    existing = find_open_stale_issue(args.title)

    if stale:
        body = poll.render_stale_issue_body(stale, stale_days=args.days)
        if existing:
            if (existing.get("body") or "").strip() == body.strip():
                print(f"Issue #{existing['number']} already up to date ({len(stale)} stale shop(s)).")
                return 0
            _run_gh(["issue", "edit", str(existing["number"]), "--body-file", "-"], stdin_text=body)
            print(f"Updated issue #{existing['number']} with {len(stale)} stale shop(s).")
        else:
            url = _run_gh(["issue", "create", "--title", args.title, "--body-file", "-"], stdin_text=body).strip()
            print(f"Opened stale-MCP issue ({len(stale)} shop(s)): {url}")
    elif existing:
        _run_gh(
            [
                "issue",
                "close",
                str(existing["number"]),
                "--comment",
                "All tracked remote HTTP MCP endpoints are back online (or removed from `shops.yaml`). Auto-closing.",
            ]
        )
        print(f"Closed issue #{existing['number']}; all endpoints recovered.")
    else:
        print(f"No MCP endpoints offline >= {args.days} days.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
