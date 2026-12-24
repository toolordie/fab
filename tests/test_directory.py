#!/usr/bin/env python3
"""Unit tests for Tool or Die directory validation and MCP poller helpers."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import poll  # noqa: E402
import validate  # noqa: E402


class TestValidation(unittest.TestCase):
    def test_real_catalog_is_valid(self) -> None:
        if not (ROOT / "shops.yaml").exists():
            self.skipTest("shops.yaml not yet populated")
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

    def test_rejects_uk_in_ships_to(self) -> None:
        bad_yaml = """
schema_version: 1
units: mm
shops:
  - id: uk-shop
    name: UK Shop
    website: https://example.com
    official: true
    type: direct
    category: cnc
    ships_to: [UK]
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


class TestPollerHelpers(unittest.TestCase):
    def test_parse_json_body(self) -> None:
        raw = json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"serverInfo": {"name": "oshcut"}}})
        parsed = poll.parse_mcp_body(raw, "application/json", expected_id=1)
        self.assertEqual(parsed["result"]["serverInfo"]["name"], "oshcut")

    def test_parse_sse_body(self) -> None:
        sse = (
            "event: message\n"
            'data: {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"list_materials"}]}}\n\n'
        )
        parsed = poll.parse_mcp_body(sse, "text/event-stream; charset=utf-8", expected_id=2)
        self.assertEqual(parsed["result"]["tools"][0]["name"], "list_materials")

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

    def test_poll_shop_auth_gated_marks_online(self) -> None:
        shop = {
            "id": "fabworks",
            "mcp": {"url": "https://api.fabworks.com/mcp", "transport": "streamable-http", "auth": "oauth"},
        }
        with mock.patch.object(poll, "post_jsonrpc", return_value=(401, {}, None, 42.0)):
            res = poll.poll_shop(shop)
        self.assertTrue(res["reachable"])
        self.assertTrue(res["auth_gated"])
        self.assertTrue(res["online"])

    def test_poll_shop_discovers_tools_and_capabilities(self) -> None:
        shop = {
            "id": "oshcut",
            "mcp": {
                "url": "https://app.oshcut.com/api/mcp",
                "transport": "streamable-http",
                "auth": "none",
                "poll_capability_tools": ["list_materials"],
            },
        }
        responses = [
            (200, {"mcp-session-id": "sess-1"}, {"jsonrpc": "2.0", "id": 1, "result": {"serverInfo": {"name": "OSH Cut"}}}, 55.0),
            (202, {}, None, 10.0),
            (200, {}, {"jsonrpc": "2.0", "id": 2, "result": {"tools": [{"name": "list_materials", "description": "List materials"}]}}, 40.0),
            (200, {}, {"jsonrpc": "2.0", "id": 10, "result": {"content": [{"type": "text", "text": "5052, 6061"}]}}, 60.0),
        ]
        with mock.patch.object(poll, "post_jsonrpc", side_effect=responses):
            res = poll.poll_shop(shop)
        self.assertTrue(res["online"])
        self.assertEqual([t["name"] for t in res["tools"]], ["list_materials"])
        self.assertIn("list_materials", res["capabilities"])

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

    def test_render_readme_singular_tool_and_escaping(self) -> None:
        shops = [
            {
                "id": "demo",
                "name": "Demo|Shop",
                "website": "https://example.com",
                "type": "direct",
                "category": "cnc",
                "mcp": {"url": "https://example.com/mcp", "auth": "none", "checkout": "cart-url"},
                "processes": {"cnc": {"file_formats": ["STEP"]}},
            }
        ]
        status_map = {"demo": {"online": True, "tool_count": 1, "auth_gated": False, "transport": "streamable-http"}}
        md = poll.render_readme_table(shops, status_map)
        self.assertIn("Online (1 tool)", md)
        self.assertIn("Demo\\|Shop", md)
        self.assertIn("| `direct` | `cart-url` |", md)

    def test_render_readme_web_quote_shop(self) -> None:
        shops = [
            {
                "id": "web-demo",
                "name": "Web Demo",
                "website": "https://example.com",
                "quote_url": "https://example.com/quote",
                "llms_txt": "https://example.com/llms.txt",
                "type": "direct",
                "category": "sheet-metal",
                "processes": {"sheet-metal": {"file_formats": ["DXF"]}},
            }
        ]
        md = poll.render_readme_table(shops, {})
        self.assertIn("Web quote ([`llms.txt`](https://example.com/llms.txt))", md)
        self.assertIn("[Quote page](https://example.com/quote)", md)
        self.assertIn("### Sheet Metal, Tube & Waterjet (1)", md)

    def test_cap_payload_truncates_oversized_response(self) -> None:
        big = {"text": "x" * 2048}
        capped = poll.cap_payload(big, max_bytes=512)
        self.assertTrue(capped["_truncated"])
        self.assertGreater(capped["_original_bytes"], 512)

    def test_poll_many_preserves_order(self) -> None:
        shops = [
            {"id": "b-shop", "mcp": {"transport": "stdio", "package": "npx b"}},
            {"id": "a-shop", "mcp": {"transport": "stdio", "package": "npx a"}},
        ]
        res = poll.poll_many(shops, max_workers=2)
        self.assertEqual(list(res.keys()), ["b-shop", "a-shop"])

    def test_post_with_retry_recovers_from_503(self) -> None:
        seq = [
            (503, {}, None, 10.0),
            (200, {}, {"jsonrpc": "2.0", "id": 1, "result": {}}, 12.0),
        ]
        with mock.patch.object(poll, "post_jsonrpc", side_effect=seq), mock.patch.object(poll.time, "sleep"):
            status, _, parsed, _ = poll.post_with_retry("https://example.com/mcp", {"id": 1}, retries=1)
        self.assertEqual(status, 200)
        self.assertIsNotNone(parsed)


if __name__ == "__main__":
    unittest.main()
