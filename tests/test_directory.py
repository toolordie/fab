#!/usr/bin/env python3
"""Real integration and unit tests for Tool or Die directory validation, PR diffing, and MCP polling.

Uses an in-process ThreadingHTTPServer speaking real Streamable HTTP JSON-RPC & SSE
(no unittest.mock stubs) so HTTP headers, redirects, retries, pagination, and parsing are tested live.
"""

from __future__ import annotations

import http.server
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_pr_shops  # noqa: E402
import poll  # noqa: E402
import validate  # noqa: E402


def _allow_local_test_url(_url: str) -> None:
    """Test-only validator permitting loopback HTTP for the local ThreadingHTTPServer fixture."""
    return


class _LocalMCPHandler(http.server.BaseHTTPRequestHandler):
    """Real HTTP handler exercising JSON-RPC, SSE, Mcp-Session-Id, pagination, retries, 401, and 308."""

    state: dict[str, Any] = {}

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, body: dict[str, Any], headers: dict[str, str] | None = None) -> None:
        raw = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_HEAD(self) -> None:
        if self.path == "/web-ok":
            self.send_response(200)
            self.end_headers()
        elif self.path == "/web-405":
            self.send_response(405)
            self.end_headers()
        elif self.path == "/web-404":
            self.send_response(404)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self) -> None:
        if self.path in ("/web-ok", "/web-405"):
            raw = b"<html>Instant Quote</html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        req = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        method = req.get("method")
        req_id = req.get("id")

        if self.path == "/auth-gated":
            self._send_json(401, {"error": "OAuth required"})
            return

        if self.path == "/redirect":
            self.send_response(308)
            self.send_header("Location", "https://www.brallyworks.com/mcp")
            self.end_headers()
            return

        if self.path == "/flaky-503":
            attempts = self.state.setdefault("flaky_attempts", 0) + 1
            self.state["flaky_attempts"] = attempts
            if attempts == 1:
                self._send_json(503, {"error": "transient"})
                return
            self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": {"ok": True}})
            return

        if self.path == "/mcp":
            if method == "initialize":
                self._send_json(
                    200,
                    {"jsonrpc": "2.0", "id": req_id, "result": {"serverInfo": {"name": "LiveTestFab"}}},
                    headers={"Mcp-Session-Id": "sess-live-42"},
                )
                return

            if self.headers.get("Mcp-Session-Id") != "sess-live-42":
                self._send_json(400, {"jsonrpc": "2.0", "id": req_id, "error": {"message": "missing session"}})
                return

            if method == "notifications/initialized":
                self.state["initialized_seen"] = True
                self.send_response(202)
                self.end_headers()
                return

            if method == "tools/list":
                cursor = (req.get("params") or {}).get("cursor")
                if not cursor:
                    sse = (
                        "event: message\n"
                        + "data: "
                        + json.dumps(
                            {
                                "jsonrpc": "2.0",
                                "id": req_id,
                                "result": {
                                    "tools": [
                                        {
                                            "name": "list_materials",
                                            "description": "List\u202e stock materials",
                                            "inputSchema": {"type": "object"},
                                        }
                                    ],
                                    "nextCursor": "page-2",
                                },
                            }
                        )
                        + "\n\n"
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                    self.send_header("Content-Length", str(len(sse)))
                    self.end_headers()
                    self.wfile.write(sse)
                    return

                self._send_json(
                    200,
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "tools": [
                                {"name": "broken_cap", "description": "Returns isError"},
                                {"name": "quote_part", "description": "Quote a part"},
                            ]
                        },
                    },
                )
                return

            if method == "tools/call":
                tool_name = (req.get("params") or {}).get("name")
                if tool_name == "list_materials":
                    self._send_json(
                        200,
                        {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": "5052, 6061"}]}},
                    )
                    return
                if tool_name == "broken_cap":
                    self._send_json(
                        200,
                        {"jsonrpc": "2.0", "id": req_id, "result": {"isError": True, "content": [{"type": "text", "text": "err"}]}},
                    )
                    return

        self._send_json(404, {"error": "unknown path"})


class TestValidation(unittest.TestCase):
    def test_real_catalog_is_valid(self) -> None:
        errors = validate.validate_catalog(ROOT / "shops.yaml", ROOT / "schema" / "shops.schema.json")
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_skill_frontmatter_is_valid(self) -> None:
        errors = validate.validate_skill_frontmatter(ROOT / "SKILL.md")
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_rejects_manufactured_in_unknown_process(self) -> None:
        bad_yaml = """
schema_version: 1
units: mm
shops:
  - id: bad-shop
    name: Bad Shop
    website: https://example.com
    official: true
    type: direct
    category: cnc
    manufactured_in:
      injection-molding: [US]
    ships_to: [US]
    mcp:
      url: https://example.com/mcp
      transport: streamable-http
      auth: none
      checkout: cart-url
    processes:
      cnc:
        file_formats: [STEP]
"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "shops.yaml"
            p.write_text(bad_yaml, encoding="utf-8")
            errors = validate.validate_catalog(p, ROOT / "schema" / "shops.schema.json")
            self.assertTrue(any("manufactured_in references 'injection-molding'" in e for e in errors))

    def test_rejects_non_official_shop(self) -> None:
        bad_yaml = """
schema_version: 1
units: mm
shops:
  - id: scraper-shop
    name: Scraper Shop
    website: https://example.com
    official: false
    type: direct
    category: cnc
    ships_to: [US]
    mcp:
      url: https://example.com/mcp
      transport: streamable-http
      auth: none
      checkout: cart-url
    processes:
      cnc:
        file_formats: [STEP]
"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "shops.yaml"
            p.write_text(bad_yaml, encoding="utf-8")
            errors = validate.validate_catalog(p, ROOT / "schema" / "shops.schema.json")
            self.assertTrue(len(errors) >= 1)

    def test_accepts_web_instant_quote_without_mcp(self) -> None:
        good_yaml = """
schema_version: 1
units: mm
shops:
  - id: web-quote-shop
    name: Web Quote Shop
    website: https://example.com
    quote_url: https://example.com/quote
    type: direct
    category: finishing-heat-treat
    ships_to: [US]
    processes:
      heat-treating:
        file_formats: [spec-only]
"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "shops.yaml"
            p.write_text(good_yaml, encoding="utf-8")
            errors = validate.validate_catalog(p, ROOT / "schema" / "shops.schema.json")
            self.assertEqual(errors, [], msg="\n".join(errors))

    def test_rejects_shop_without_mcp_or_quote_url(self) -> None:
        bad_yaml = """
schema_version: 1
units: mm
shops:
  - id: neither-shop
    name: Neither Shop
    website: https://example.com
    type: direct
    category: cnc
    ships_to: [US]
    processes:
      cnc:
        file_formats: [STEP]
"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "shops.yaml"
            p.write_text(bad_yaml, encoding="utf-8")
            errors = validate.validate_catalog(p, ROOT / "schema" / "shops.schema.json")
            self.assertTrue(len(errors) >= 1)

    def test_rejects_uk_subdivision_and_duplicate_quote_url(self) -> None:
        bad_yaml = """
schema_version: 1
units: mm
shops:
  - id: uk-shop-1
    name: UK Shop 1
    website: https://example.com
    quote_url: https://example.com/quote
    type: direct
    category: cnc
    locations: [UK]
    ships_to: [UK-ENG]
    processes:
      cnc:
        file_formats: [STEP]
  - id: uk-shop-2
    name: UK Shop 2
    website: https://example.org
    quote_url: https://example.com/quote/
    type: direct
    category: cnc
    ships_to: [GB]
    processes:
      cnc:
        file_formats: [STEP]
"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "shops.yaml"
            p.write_text(bad_yaml, encoding="utf-8")
            errors = validate.validate_catalog(p, ROOT / "schema" / "shops.schema.json")
            self.assertTrue(any("Duplicate quote_url" in e for e in errors))
            self.assertTrue(any("UK" in e for e in errors))

    def test_find_changed_shop_ids(self) -> None:
        old_doc = {"shops": [{"id": "a", "name": "A"}, {"id": "b", "name": "B"}]}
        new_doc = {"shops": [{"id": "a", "name": "A"}, {"id": "b", "name": "B2"}, {"id": "c", "name": "C"}]}
        self.assertEqual(check_pr_shops.find_changed_shop_ids(old_doc, new_doc), ["b", "c"])


class TestPollerIntegration(unittest.TestCase):
    server: http.server.ThreadingHTTPServer
    thread: threading.Thread
    base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        _LocalMCPHandler.state = {}
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _LocalMCPHandler)
        port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_live_http_mcp_session_pagination_sse_sanitization_and_capabilities(self) -> None:
        _LocalMCPHandler.state.clear()
        shop = {
            "id": "live-test-fab",
            "mcp": {
                "url": f"{self.base_url}/mcp",
                "transport": "streamable-http",
                "auth": "none",
                "poll_capability_tools": ["list_materials", "broken_cap"],
            },
        }
        res = poll.poll_shop(shop, backoff_s=0.0, url_validator=_allow_local_test_url)
        self.assertTrue(res["online"])
        self.assertTrue(_LocalMCPHandler.state.get("initialized_seen"))
        self.assertEqual(res["server_info"], {"name": "LiveTestFab"})
        # Verified SSE page 1 + JSON page 2 pagination + BiDi char stripping
        self.assertEqual([t["name"] for t in res["tools"]], ["list_materials", "broken_cap", "quote_part"])
        self.assertNotIn("\u202e", res["tools"][0]["description"])
        # Verified valid capability cached and isError capability skipped
        self.assertIn("list_materials", res["capabilities"])
        self.assertNotIn("broken_cap", res["capabilities"])

    def test_live_http_auth_gated_marks_online(self) -> None:
        shop = {
            "id": "oauth-fab",
            "mcp": {"url": f"{self.base_url}/auth-gated", "transport": "streamable-http", "auth": "oauth"},
        }
        res = poll.poll_shop(shop, backoff_s=0.0, url_validator=_allow_local_test_url)
        self.assertTrue(res["reachable"])
        self.assertTrue(res["auth_gated"])
        self.assertTrue(res["online"])

    def test_live_http_redirect_is_not_followed(self) -> None:
        shop = {
            "id": "redir-fab",
            "mcp": {"url": f"{self.base_url}/redirect", "transport": "streamable-http", "auth": "none"},
        }
        res = poll.poll_shop(shop, backoff_s=0.0, url_validator=_allow_local_test_url)
        self.assertFalse(res["online"])
        self.assertEqual(res["http_status"], 308)
        self.assertIn("https://www.brallyworks.com/mcp", res["error"])

    def test_live_http_503_retry_recovers(self) -> None:
        _LocalMCPHandler.state["flaky_attempts"] = 0
        status, _, parsed, _ = poll.post_with_retry(
            f"{self.base_url}/flaky-503",
            {"jsonrpc": "2.0", "id": 1, "method": "ping"},
            retries=1,
            backoff_s=0.0,
            url_validator=_allow_local_test_url,
        )
        self.assertEqual(status, 200)
        self.assertEqual(parsed["result"]["ok"], True)

    def test_live_web_url_probe_handles_200_405_fallback_and_404(self) -> None:
        ok, st, err = poll.probe_web_url(f"{self.base_url}/web-ok", url_validator=_allow_local_test_url)
        self.assertTrue(ok)
        self.assertEqual(st, 200)
        self.assertIsNone(err)

        ok2, st2, _ = poll.probe_web_url(f"{self.base_url}/web-405", url_validator=_allow_local_test_url)
        self.assertTrue(ok2)
        self.assertEqual(st2, 200)

        ok3, st3, err3 = poll.probe_web_url(f"{self.base_url}/web-404", url_validator=_allow_local_test_url)
        self.assertFalse(ok3)
        self.assertEqual(st3, 404)
        self.assertIn("404", err3 or "")

    def test_blocks_non_global_and_http_urls(self) -> None:
        for bad in (
            "http://example.com/mcp",
            "https://127.0.0.1/mcp",
            "https://169.254.169.254/latest/meta-data",
            "https://example.com:8443/mcp",
        ):
            with self.assertRaises(ValueError):
                poll.validate_public_https_url(bad)

    def test_meaningful_diff_ignores_timestamp_and_latency(self) -> None:
        old = {
            "schema_version": 1,
            "generated_at": "2026-12-24T00:00:00Z",
            "shops": {
                "oshcut": {
                    "online": True,
                    "reachable": True,
                    "auth_gated": False,
                    "latency_ms": 110.2,
                    "server_info": {"name": "OSH Cut"},
                    "tool_count": 1,
                    "tool_names": ["quote_cart"],
                    "capability_keys": [],
                    "error": None,
                }
            },
        }
        new = json.loads(json.dumps(old))
        new["generated_at"] = "2026-12-24T06:00:00Z"
        new["shops"]["oshcut"]["latency_ms"] = 245.8

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "status.json"
            path.write_text(json.dumps(old), encoding="utf-8")
            self.assertFalse(poll.has_meaningful_change(path, new))

            new["shops"]["oshcut"]["tool_count"] = 2
            new["shops"]["oshcut"]["tool_names"].append("list_taps")
            self.assertTrue(poll.has_meaningful_change(path, new))

    def test_write_shop_caches_preserves_transient_outage_and_prunes_removed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cdir = Path(tmp) / "cache"
            cdir.mkdir()
            (cdir / "removed-shop.json").write_text("{}", encoding="utf-8")
            (cdir / "flaky-shop.json").write_text('{"id":"flaky-shop"}', encoding="utf-8")
            full = {
                "oshcut": {
                    "url": "https://app.oshcut.com/api/mcp",
                    "server_info": {"name": "OSH Cut"},
                    "tools": [{"name": "list_materials", "description": "List", "inputSchema": {}}],
                    "capabilities": {},
                },
                "flaky-shop": {
                    "url": "https://flaky.example.com/mcp",
                    "server_info": None,
                    "tools": [],
                    "capabilities": {},
                },
            }
            changed = poll.write_shop_caches(cdir, full, active_mcp_ids={"oshcut", "flaky-shop"})
            self.assertTrue(changed)
            saved = json.loads((cdir / "oshcut.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["_trust"], "untrusted-vendor-data")
            self.assertFalse((cdir / "removed-shop.json").exists())
            self.assertTrue((cdir / "flaky-shop.json").exists())
            self.assertFalse(poll.write_shop_caches(cdir, full, active_mcp_ids={"oshcut", "flaky-shop"}))

    def test_render_readme_tables(self) -> None:
        shops = [
            {
                "id": "demo",
                "name": "Demo|Shop",
                "website": "https://example.com",
                "type": "direct",
                "category": "cnc",
                "mcp": {"url": "https://example.com/mcp", "auth": "none", "checkout": "cart-url"},
                "processes": {"cnc": {"file_formats": ["STEP"]}},
            },
            {
                "id": "web-demo",
                "name": "Web Demo",
                "website": "https://example.com",
                "quote_url": "https://example.com/quote",
                "llms_txt": "https://example.com/llms.txt",
                "type": "direct",
                "category": "sheet-metal",
                "processes": {"sheet-metal": {"file_formats": ["DXF"]}},
            },
        ]
        status_map = {"demo": {"online": True, "tool_count": 1, "auth_gated": False, "transport": "streamable-http"}}
        md = poll.render_readme_table(shops, status_map)
        self.assertIn("Online (1 tool)", md)
        self.assertIn("Demo\\|Shop", md)
        self.assertIn("Web quote ([`llms.txt`](https://example.com/llms.txt))", md)
        self.assertIn("[Quote page](https://example.com/quote)", md)
        self.assertIn("### Sheet Metal, Tube & Waterjet (1)", md)

    def test_cap_payload_truncates_oversized_response(self) -> None:
        big = {"text": "x" * 2048}
        capped = poll.cap_payload(big, max_bytes=512)
        self.assertTrue(capped["_truncated"])
        self.assertGreater(capped["_original_bytes"], 512)


if __name__ == "__main__":
    unittest.main()
