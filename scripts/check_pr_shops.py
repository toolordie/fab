#!/usr/bin/env python3
"""Detect shops added or modified in a pull request and probe them via scripts/poll.py."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent


def find_changed_shop_ids(old_shops_doc: dict[str, Any], new_shops_doc: dict[str, Any]) -> list[str]:
    """Return IDs of shops that were added or whose entry changed compared to base."""
    old_map = {s["id"]: s for s in (old_shops_doc.get("shops") or []) if isinstance(s, dict) and "id" in s}
    new_list = [s for s in (new_shops_doc.get("shops") or []) if isinstance(s, dict) and "id" in s]
    return [s["id"] for s in new_list if old_map.get(s["id"]) != s]


def load_base_shops(base_sha: str, repo_root: Path = ROOT) -> dict[str, Any]:
    proc = subprocess.run(
        ["git", "show", f"{base_sha}:shops.yaml"],
        cwd=repo_root,
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0:
        return yaml.safe_load(proc.stdout) or {"shops": []}
    if "exists on disk, but not in" in proc.stderr or "does not exist" in proc.stderr:
        return {"shops": []}
    raise RuntimeError(f"Failed to read {base_sha}:shops.yaml: {proc.stderr.strip()}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe shops added or modified relative to a base git SHA")
    parser.add_argument("--base-sha", required=True, help="Git SHA of the PR base branch")
    parser.add_argument("--shops", type=Path, default=ROOT / "shops.yaml")
    args = parser.parse_args()

    old_doc = load_base_shops(args.base_sha, repo_root=args.shops.resolve().parent)
    new_doc = yaml.safe_load(args.shops.read_text(encoding="utf-8")) or {"shops": []}
    changed = find_changed_shop_ids(old_doc, new_doc)

    if not changed:
        print("No shop entries added or modified.")
        return 0

    cmd = [sys.executable, str(ROOT / "scripts" / "poll.py"), "--check-only"]
    for sid in changed:
        cmd.extend(["--shop", sid])
    print("Probing changed shops:", changed)
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
