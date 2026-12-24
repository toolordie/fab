#!/usr/bin/env python3
"""Poll official MCP endpoints in shops.yaml, record liveness + tools, and refresh outputs.

Architecture:
- status.json       (~40 KB)  Lean liveness + tool counts + server info for every shop.
- directory.json    (~55 KB)  Merged shops.yaml facts + live status + cache pointer (fast routing for any model).
- cache/<id>.json   (per-shop) Full MCP inputSchemas + polled capability payloads (untrusted vendor data).
- README.md         Auto-updated Markdown table between SHOPS_TABLE markers.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import ipaddress
import json
import re
import socket
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SHOPS = ROOT / "shops.yaml"
DEFAULT_STATUS = ROOT / "status.json"
DEFAULT_DIRECTORY = ROOT / "directory.json"
DEFAULT_CACHE_DIR = ROOT / "cache"
DEFAULT_README = ROOT / "README.md"

MCP_PROTOCOL_VERSION = "2025-03-26"
USER_AGENT = "toolordie-fab-poller/1.0 (+https://github.com/toolordie/fab)"
MAX_HTTP_BYTES = 2 * 1024 * 1024
MAX_CAPABILITY_BYTES = 65_536
MAX_SERVER_INFO_BYTES = 2_048
MAX_TOOL_NAME = 64
MAX_TOOL_DESC = 2_000
SHOP_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")

TABLE_START = "<!-- SHOPS_TABLE:START -->"
TABLE_END = "<!-- SHOPS_TABLE:END -->"


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject HTTP redirects instead of auto-following them (prevents downgrade/SSRF)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirectHandler())


def sanitize_text(value: str, max_len: int | None = None) -> str:
    """Strip Unicode control/BiDi/format characters (keeping normal whitespace)."""
    cleaned = "".join(
        ch for ch in value if ch in ("\n", "\t", " ") or unicodedata.category(ch) not in ("Cc", "Cf")
    ).strip()
    if max_len is not None and len(cleaned) > max_len:
        return cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def validate_public_https_url(url: str) -> None:
    """Reject non-HTTPS URLs, non-443 ports, and private/loopback/link-local IP targets."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError(f"Only public https:// URLs are allowed (got {url!r})")
    if parsed.port not in (None, 443):
        raise ValueError(f"Only default HTTPS port 443 is allowed (got port {parsed.port})")

    host = parsed.hostname
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_global:
            raise ValueError(f"Blocked non-global IP literal: {host}")
        return
    except ValueError as exc:
        if "Blocked non-global" in str(exc):
            raise

    infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    if not infos:
        raise ValueError(f"DNS returned no addresses for {host}")
    for _, _, _, _, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if not ip.is_global:
            raise ValueError(f"Blocked non-global resolved IP {ip} for host {host}")


def parse_mcp_body(raw_body: str, content_type: str, expected_id: int | None = None) -> dict[str, Any] | None:
    """Parse either application/json or text/event-stream (SSE) MCP JSON-RPC responses."""
    text = raw_body.strip()
    if not text:
        return None

    if "text/event-stream" in content_type.lower() or text.startswith("event:") or text.startswith("data:"):
        last_json: dict[str, Any] | None = None
        data_buf: list[str] = []

        def flush_event() -> dict[str, Any] | None:
            if not data_buf:
                return None
            joined = "\n".join(data_buf).strip()
            data_buf.clear()
            if not joined or joined == "[DONE]":
                return None
            try:
                parsed = json.loads(joined)
                return parsed if isinstance(parsed, dict) else None
            except json.JSONDecodeError:
                return None

        for line in text.splitlines() + [""]:
            stripped = line.strip()
            if not stripped:
                obj = flush_event()
                if obj is not None:
                    last_json = obj
                    if ("result" in obj or "error" in obj) and (
                        expected_id is None or obj.get("id") == expected_id
                    ):
                        return obj
            elif stripped.startswith("data:"):
                data_buf.append(stripped[5:].strip())
        return last_json

    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def post_jsonrpc(
    url: str,
    payload: dict[str, Any],
    session_id: str | None = None,
    timeout: float = 15.0,
) -> tuple[int, dict[str, str], dict[str, Any] | None, float]:
    """Send a bounded, non-redirecting JSON-RPC POST to a public Streamable HTTP MCP endpoint."""
    validate_public_https_url(url)
    expected_id = payload.get("id") if isinstance(payload.get("id"), int) else None
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": USER_AGENT,
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id

    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    t0 = time.monotonic()
    try:
        with _OPENER.open(req, timeout=timeout) as resp:
            elapsed_ms = round((time.monotonic() - t0) * 1000.0, 1)
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            raw_bytes = resp.read(MAX_HTTP_BYTES + 1)
            if len(raw_bytes) > MAX_HTTP_BYTES:
                raise ValueError(f"Response exceeded {MAX_HTTP_BYTES} byte safety cap")
            raw = raw_bytes.decode("utf-8", errors="replace")
            parsed = parse_mcp_body(raw, resp_headers.get("content-type", ""), expected_id=expected_id)
            return resp.status, resp_headers, parsed, elapsed_ms
    except urllib.error.HTTPError as exc:
        elapsed_ms = round((time.monotonic() - t0) * 1000.0, 1)
        resp_headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        raw = ""
        try:
            raw = exc.read(MAX_HTTP_BYTES).decode("utf-8", errors="replace")
        except Exception:
            pass
        parsed = parse_mcp_body(raw, resp_headers.get("content-type", ""), expected_id=expected_id)
        return exc.code, resp_headers, parsed, elapsed_ms


def cap_payload(value: Any, max_bytes: int = MAX_CAPABILITY_BYTES) -> Any:
    """Prevent giant vendor tool payloads from bloating git history."""
    encoded = json.dumps(value, ensure_ascii=False).encode("utf-8")
    if len(encoded) <= max_bytes:
        return value
    preview = encoded[: max_bytes - 256].decode("utf-8", errors="ignore")
    return {
        "_truncated": True,
        "_original_bytes": len(encoded),
        "_preview": preview,
    }


def post_with_retry(
    url: str,
    payload: dict[str, Any],
    session_id: str | None = None,
    timeout: float = 15.0,
    retries: int = 1,
) -> tuple[int, dict[str, str], dict[str, Any] | None, float]:
    """Retry once on transient network errors or 5xx responses."""
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            status, headers, parsed, latency_ms = post_jsonrpc(
                url, payload, session_id=session_id, timeout=timeout
            )
            if status >= 500 and attempt < retries:
                time.sleep(1.5)
                continue
            return status, headers, parsed, latency_ms
        except ValueError:
            raise
        except Exception as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(1.5)
                continue
            raise
    assert last_exc is not None
    raise last_exc


def poll_shop(
    shop: dict[str, Any],
    timeout: float = 15.0,
    retries: int = 1,
    poll_capabilities: bool = True,
) -> dict[str, Any]:
    """Probe one shop's MCP endpoint for liveness, server info, tools, and optional capability calls."""
    mcp = shop.get("mcp") or {}
    transport = mcp.get("transport")
    url = mcp.get("url")
    auth = mcp.get("auth", "none")

    result: dict[str, Any] = {
        "id": shop["id"],
        "transport": transport,
        "url": url,
        "online": False,
        "reachable": False,
        "auth_gated": False,
        "http_status": None,
        "latency_ms": None,
        "server_info": None,
        "tools": [],
        "capabilities": {},
        "error": None,
    }

    if transport != "streamable-http" or not url:
        result["error"] = f"Skipped remote poll (transport={transport})"
        return result

    init_payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": MCP_PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "toolordie-poller", "version": "1.0.0"},
        },
    }

    try:
        status, headers, parsed, latency_ms = post_with_retry(
            url, init_payload, timeout=timeout, retries=retries
        )
    except Exception as exc:
        result["error"] = f"Network error: {exc}"
        return result

    result["http_status"] = status
    result["latency_ms"] = latency_ms

    # OAuth / API-key-protected servers often respond 401/403 on unauthenticated initialize.
    if status in (401, 403):
        result["reachable"] = True
        result["auth_gated"] = True
        result["online"] = auth in ("api-key", "oauth", "guest-token", "tiered")
        if not result["online"]:
            result["error"] = f"Unexpected HTTP {status} for auth={auth}"
        return result

    if status in (301, 302, 303, 307, 308):
        loc = headers.get("location")
        result["error"] = f"HTTP {status} redirect -> {loc}" if loc else f"HTTP {status}"
        return result

    if status < 200 or status >= 300:
        result["error"] = f"HTTP {status}"
        return result

    result["reachable"] = True
    session_id = headers.get("mcp-session-id")

    if parsed and isinstance(parsed.get("result"), dict):
        result["online"] = True
        init_res = parsed["result"]
        if isinstance(init_res.get("serverInfo"), dict):
            result["server_info"] = cap_payload(init_res["serverInfo"], max_bytes=MAX_SERVER_INFO_BYTES)
    elif parsed and "error" in parsed:
        result["error"] = f"JSON-RPC error: {parsed['error']}"
        return result
    else:
        result["error"] = "Unparseable MCP initialize response"
        return result

    # Best-effort initialized notification
    try:
        post_jsonrpc(
            url,
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            session_id=session_id,
            timeout=min(timeout, 8.0),
        )
    except Exception:
        pass

    # Discover tools via tools/list
    try:
        t_status, _, t_parsed, _ = post_with_retry(
            url,
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            session_id=session_id,
            timeout=timeout,
            retries=retries,
        )
        if 200 <= t_status < 300 and t_parsed and isinstance(t_parsed.get("result"), dict):
            raw_tools = t_parsed["result"].get("tools") or []
            cleaned_tools = []
            for tool in raw_tools:
                if not isinstance(tool, dict) or not tool.get("name"):
                    continue
                cleaned_tools.append(
                    {
                        "name": sanitize_text(str(tool["name"]), max_len=MAX_TOOL_NAME),
                        "description": sanitize_text(str(tool.get("description") or ""), max_len=MAX_TOOL_DESC),
                        "inputSchema": tool.get("inputSchema") or {},
                    }
                )
            result["tools"] = cleaned_tools
    except Exception as exc:
        result["error"] = f"tools/list failed: {exc}"

    # Optional zero-arg read-only capability tools (skipped on untrusted PR --check-only runs)
    if poll_capabilities:
        cap_tools = mcp.get("poll_capability_tools") or []
        discovered_names = {t["name"] for t in result["tools"]}
        for idx, tool_name in enumerate(cap_tools, start=10):
            if discovered_names and tool_name not in discovered_names:
                continue
            try:
                c_status, _, c_parsed, _ = post_jsonrpc(
                    url,
                    {
                        "jsonrpc": "2.0",
                        "id": idx,
                        "method": "tools/call",
                        "params": {"name": tool_name, "arguments": {}},
                    },
                    session_id=session_id,
                    timeout=timeout,
                )
                if 200 <= c_status < 300 and c_parsed and isinstance(c_parsed.get("result"), dict):
                    tool_res = c_parsed["result"]
                    if tool_res.get("isError"):
                        continue
                    result["capabilities"][tool_name] = cap_payload(tool_res)
            except Exception:
                continue

    return result


def build_lean_status(
    schema_version: int,
    generated_at: str | None,
    full_results: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Build compact status.json without giant inputSchemas or capability blobs."""
    lean_shops: dict[str, dict[str, Any]] = {}
    for sid, res in full_results.items():
        tools = res.get("tools") or []
        caps = res.get("capabilities") or {}
        has_cache = bool(tools or caps)
        lean_shops[sid] = {
            "transport": res.get("transport"),
            "url": res.get("url"),
            "online": res.get("online"),
            "reachable": res.get("reachable"),
            "auth_gated": res.get("auth_gated"),
            "http_status": res.get("http_status"),
            "latency_ms": res.get("latency_ms"),
            "server_info": res.get("server_info"),
            "tool_count": len(tools),
            "tool_names": [t["name"] for t in tools],
            "capability_keys": sorted(caps.keys()),
            "cache_file": f"cache/{sid}.json" if has_cache else None,
            "error": res.get("error"),
        }
    return {
        "schema_version": schema_version,
        "generated_at": generated_at,
        "shops": lean_shops,
    }


def build_meaningful_snapshot(status_doc: dict[str, Any]) -> dict[str, Any]:
    """Strip volatile fields (timestamps, millisecond jitter) so Actions only commit on real diffs."""
    stripped_shops = {}
    for shop_id, entry in sorted((status_doc.get("shops") or {}).items()):
        stripped_shops[shop_id] = {
            "online": entry.get("online"),
            "reachable": entry.get("reachable"),
            "auth_gated": entry.get("auth_gated"),
            "server_info": entry.get("server_info"),
            "tool_count": entry.get("tool_count"),
            "tool_names": entry.get("tool_names"),
            "capability_keys": entry.get("capability_keys"),
            "error": entry.get("error"),
        }
    return {"schema_version": status_doc.get("schema_version"), "shops": stripped_shops}


def has_meaningful_change(existing_path: Path, new_status: dict[str, Any]) -> bool:
    if not existing_path.exists():
        return True
    try:
        old_status = json.loads(existing_path.read_text(encoding="utf-8"))
    except Exception:
        return True
    return build_meaningful_snapshot(old_status) != build_meaningful_snapshot(new_status)


def write_shop_caches(
    cache_dir: Path,
    full_results: dict[str, dict[str, Any]],
    prune_removed: bool = False,
) -> bool:
    """Write per-shop cache/<id>.json files with full tool schemas & polled capabilities."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    resolved_cache_dir = cache_dir.resolve()
    changed = False
    active_files: set[str] = set()

    for sid, res in full_results.items():
        if not SHOP_ID_RE.match(sid):
            raise ValueError(f"Refusing unsafe shop id for cache path: {sid!r}")
        tools = res.get("tools") or []
        caps = res.get("capabilities") or {}
        if not tools and not caps:
            continue
        filename = f"{sid}.json"
        active_files.add(filename)
        payload = {
            "_trust": "untrusted-vendor-data",
            "id": sid,
            "url": res.get("url"),
            "server_info": res.get("server_info"),
            "tools": tools,
            "capabilities": caps,
        }
        rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        target = (cache_dir / filename).resolve()
        if target.parent != resolved_cache_dir:
            raise ValueError(f"Cache path escaped cache_dir: {target}")
        if not target.exists() or target.read_text(encoding="utf-8") != rendered:
            target.write_text(rendered, encoding="utf-8")
            changed = True

    if prune_removed:
        for existing in cache_dir.glob("*.json"):
            if existing.name not in active_files:
                existing.unlink()
                changed = True

    return changed


def escape_md(text: str) -> str:
    return text.replace("|", "\\|").replace("`", "\\`").replace("\n", " ").replace("\r", " ")


def render_readme_table(shops: list[dict[str, Any]], status_map: dict[str, dict[str, Any]]) -> str:
    categories = sorted({s.get("category", "") for s in shops})
    online_count = sum(1 for s in status_map.values() if s.get("online"))
    summary_line = (
        f"**{len(shops)} official MCP shops** across **{len(categories)} categories**"
        + (f" ({online_count} verified online on last poll)." if status_map else " (awaiting first live poll).")
        + " *(`?` in HQ / Made In or Ships To means unverified — we never guess geography.)*"
    )
    lines = [
        summary_line,
        "",
        "| Shop | Category | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP Endpoint |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for shop in sorted(shops, key=lambda s: (s.get("category", ""), s.get("name", "").lower())):
        sid = shop["id"]
        st = status_map.get(sid)
        if st is None:
            badge = "Unpolled"
        elif st.get("online"):
            tcount = st.get("tool_count") if "tool_count" in st else len(st.get("tools") or [])
            if tcount:
                unit = "tool" if tcount == 1 else "tools"
                badge = f"Online ({tcount} {unit})"
            elif st.get("auth_gated"):
                badge = "Online (auth)"
            else:
                badge = "Online"
        elif st.get("transport") != "streamable-http":
            badge = f"`{escape_md(str(st.get('transport')))}`"
        else:
            badge = "Offline"

        procs = ", ".join(f"`{escape_md(p)}`" for p in (shop.get("processes") or {}).keys())
        inc = shop.get("incorporated_in") or "?"
        mfg_countries = sorted(
            {c for countries in (shop.get("manufactured_in") or {}).values() for c in countries}
        )
        geo = f"{inc} / {', '.join(mfg_countries)}" if mfg_countries else inc
        ships = ", ".join(shop.get("ships_to") or []) or "?"
        mcp = shop.get("mcp") or {}
        endpoint = mcp.get("url") or mcp.get("package") or ""
        endpoint_cell = f"`{escape_md(endpoint)}`" if endpoint else "—"
        name_link = f"[{escape_md(shop['name'])}]({shop['website']})"
        lines.append(
            f"| {name_link} | `{shop['category']}` | `{shop['type']}` | `{mcp.get('checkout', '?')}` "
            f"| {procs} | `{mcp.get('auth', 'none')}` | {geo} | {ships} | {badge} | {endpoint_cell} |"
        )
    return "\n".join(lines)


def update_readme(readme_path: Path, table_md: str) -> None:
    if not readme_path.exists():
        return
    text = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(TABLE_START) + r".*?" + re.escape(TABLE_END),
        flags=re.DOTALL,
    )
    replacement = f"{TABLE_START}\n{table_md}\n{TABLE_END}"
    if pattern.search(text):
        updated = pattern.sub(replacement, text, count=1)
        readme_path.write_text(updated, encoding="utf-8")


def build_merged_directory(
    shops_doc: dict[str, Any],
    lean_status_doc: dict[str, Any],
) -> dict[str, Any]:
    """Build compact directory.json (~55 KB): all shop capability facts + lean live pointer to cache/<id>.json."""
    status_map = lean_status_doc.get("shops") or {}
    merged_shops = []
    for shop in shops_doc["shops"]:
        entry = dict(shop)
        sid = shop["id"]
        st = status_map.get(sid)
        if st:
            entry["live"] = {
                "online": st.get("online"),
                "auth_gated": st.get("auth_gated"),
                "tool_count": st.get("tool_count", 0),
                "capability_keys": st.get("capability_keys", []),
                "cache_file": st.get("cache_file"),
            }
        merged_shops.append(entry)
    return {
        "schema_version": shops_doc["schema_version"],
        "units": shops_doc["units"],
        "generated_at": lean_status_doc.get("generated_at"),
        "shops": merged_shops,
    }


def poll_many(
    shops: list[dict[str, Any]],
    timeout: float = 15.0,
    max_workers: int = 12,
    poll_capabilities: bool = True,
) -> dict[str, dict[str, Any]]:
    """Concurrently poll a list of shops while preserving deterministic id ordering."""
    results: dict[str, dict[str, Any]] = {}
    worker_count = max(1, min(max_workers, len(shops)))
    with ThreadPoolExecutor(max_workers=worker_count) as pool:
        future_map = {
            pool.submit(poll_shop, shop, timeout, 1, poll_capabilities): shop["id"] for shop in shops
        }
        for fut in as_completed(future_map):
            sid = future_map[fut]
            results[sid] = fut.result()
    return {shop["id"]: results[shop["id"]] for shop in shops}


def format_compact_directory(merged: dict[str, Any]) -> str:
    """Format valid JSON with one shop per line (~58 KB, ~75 lines) so small agents read it in one call."""
    shop_lines = [
        "    " + json.dumps(shop, ensure_ascii=False, separators=(",", ":"))
        for shop in merged["shops"]
    ]
    header = (
        "{\n"
        f'  "schema_version": {json.dumps(merged["schema_version"])},\n'
        f'  "units": {json.dumps(merged["units"])},\n'
        f'  "generated_at": {json.dumps(merged.get("generated_at"))},\n'
        '  "shops": [\n'
    )
    return header + ",\n".join(shop_lines) + "\n  ]\n}\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Poll official MCP shops in shops.yaml")
    parser.add_argument("--shops", type=Path, default=DEFAULT_SHOPS)
    parser.add_argument("--status-out", type=Path, default=DEFAULT_STATUS)
    parser.add_argument("--directory-out", type=Path, default=DEFAULT_DIRECTORY)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument("--shop", action="append", dest="shop_ids", help="Poll only specified shop id(s)")
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--workers", type=int, default=12, help="Concurrent HTTP polling workers")
    parser.add_argument("--write", action="store_true", help="Write status.json, directory.json, cache/, and README")
    parser.add_argument("--force-write", action="store_true", help="Write even if only timestamps/latency changed")
    parser.add_argument("--check-only", action="store_true", help="Exit non-zero if any polled HTTP shop is unreachable")
    parser.add_argument(
        "--render-offline",
        action="store_true",
        help="Offline mode: regenerate directory.json and README table from shops.yaml without polling",
    )
    args = parser.parse_args()

    if args.shop_ids and args.write:
        print("Error: --write cannot be combined with --shop (would overwrite full directory).", file=sys.stderr)
        return 2

    shops_doc = yaml.safe_load(args.shops.read_text(encoding="utf-8"))
    all_shops = shops_doc["shops"]

    if args.render_offline:
        existing_status_doc: dict[str, Any] = {
            "schema_version": shops_doc["schema_version"],
            "generated_at": None,
            "shops": {},
        }
        if args.status_out.exists():
            try:
                existing_status_doc = json.loads(args.status_out.read_text(encoding="utf-8"))
            except Exception:
                pass
        merged = build_merged_directory(shops_doc, existing_status_doc)
        args.directory_out.write_text(format_compact_directory(merged), encoding="utf-8")
        table_md = render_readme_table(all_shops, existing_status_doc.get("shops") or {})
        update_readme(args.readme, table_md)
        print(f"Rendered offline directory.json and README table for {len(all_shops)} shops.")
        return 0

    if args.shop_ids:
        wanted = set(args.shop_ids)
        target_shops = [s for s in all_shops if s["id"] in wanted]
        missing = wanted - {s["id"] for s in target_shops}
        if missing:
            print(f"Unknown shop id(s): {sorted(missing)}", file=sys.stderr)
            return 2
    else:
        target_shops = all_shops

    full_results = poll_many(
        target_shops,
        timeout=args.timeout,
        max_workers=args.workers,
        poll_capabilities=not args.check_only,
    )
    failures = 0
    for shop in target_shops:
        res = full_results[shop["id"]]
        state = "ONLINE" if res["online"] else ("SKIP" if res["transport"] != "streamable-http" else "OFFLINE")
        tools_n = len(res["tools"])
        print(
            f"[{state:7s}] {shop['id']:28s} http={res['http_status']} "
            f"tools={tools_n:2d} latency={res['latency_ms']}ms"
            + (f" err={res['error']}" if res["error"] else "")
        )
        if args.check_only and res["transport"] == "streamable-http" and not res["online"]:
            failures += 1

    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    lean_status_doc = build_lean_status(shops_doc["schema_version"], now_iso, full_results)

    if args.write:
        cache_changed = write_shop_caches(args.cache_dir, full_results, prune_removed=True)
        if args.force_write or cache_changed or has_meaningful_change(args.status_out, lean_status_doc):
            args.status_out.write_text(json.dumps(lean_status_doc, indent=2) + "\n", encoding="utf-8")
            merged = build_merged_directory(shops_doc, lean_status_doc)
            args.directory_out.write_text(format_compact_directory(merged), encoding="utf-8")
            table_md = render_readme_table(all_shops, lean_status_doc["shops"])
            update_readme(args.readme, table_md)
            print("Updated status.json, directory.json, cache/, and README.md")
        else:
            print("No meaningful change detected; skipping status/directory writes.")

    if args.check_only and failures:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
